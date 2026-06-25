"""Validate and sanitize LaTeX for R Markdown / Pandoc / xelatex export."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from lecture_mvp.models import StudyGuide

MATH_COMMANDS = (
    r"mathbb|mathrm|mathbf|mathit|mathcal|mathfrak|mathsf|mathtt|"
    r"sum|prod|frac|infty|lambda|mid|cdot|times|leq|geq|neq|approx|equiv|"
    r"alpha|beta|gamma|delta|epsilon|varepsilon|sigma|tau|pi|mu|nu|rho|theta|"
    r"left|right|begin|end|text|operatorname|overline|underline|hat|bar|tilde|vec|"
    r"log|ln|exp|min|max|sup|inf|lim|det|dim|partial|nabla|ell|emptyset|"
    r"subset|supset|cup|cap|pm|mp|to|mapsto|le|ge|ne|P|E|Pr"
)

LATEX_COMMAND_RE = re.compile(
    rf"\\(?:{MATH_COMMANDS})\b(?:\{{[^{{}}]*\}})?"
)

SUBSCRIPT_RE = re.compile(
    r"(?<![\\$])(?:[A-Za-z][A-Za-z0-9]*(?:_\{{[^{{}}]+\}}|_[A-Za-z0-9]+)+)"
)

MATRIX_ENV_RE = re.compile(
    r"\\begin\{(pmatrix|bmatrix|matrix|vmatrix|Vmatrix)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)

DISPLAY_MATH_RE = re.compile(r"\\\[(.*?)\\\]", re.DOTALL)
INLINE_MATH_RE = re.compile(r"\\\((.*?)\\\)", re.DOTALL)
DOLLAR_DISPLAY_RE = re.compile(r"\$\$(.*?)\$\$", re.DOTALL)
DOLLAR_INLINE_RE = re.compile(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", re.DOTALL)


@dataclass
class MathValidationReport:
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def sanitize_study_guide(study_guide: StudyGuide) -> tuple[StudyGuide, MathValidationReport]:
    report = MathValidationReport()
    data = study_guide.model_dump()

    data["overview"] = _sanitize_field("overview", data["overview"], report)
    for topic_index, topic in enumerate(data["topics"], start=1):
        prefix = f"topics[{topic_index}]"
        topic["summary"] = _sanitize_field(f"{prefix}.summary", topic["summary"], report)
        for item_index, concept in enumerate(topic["key_concepts"], start=1):
            concept["explanation"] = _sanitize_field(
                f"{prefix}.key_concepts[{item_index}].explanation",
                concept["explanation"],
                report,
            )
        for item_index, definition in enumerate(topic["definitions"], start=1):
            definition["definition"] = _sanitize_field(
                f"{prefix}.definitions[{item_index}].definition",
                definition["definition"],
                report,
            )
        for item_index, question in enumerate(topic["practice_questions"], start=1):
            question["question"] = _sanitize_field(
                f"{prefix}.practice_questions[{item_index}].question",
                question["question"],
                report,
            )
            if question.get("hint"):
                question["hint"] = _sanitize_field(
                    f"{prefix}.practice_questions[{item_index}].hint",
                    question["hint"],
                    report,
                )

    return StudyGuide.model_validate(data), report


def sanitize_text(text: str) -> tuple[str, MathValidationReport]:
    report = MathValidationReport()
    sanitized = _sanitize_field("text", text, report)
    return sanitized, report


def _sanitize_field(field_name: str, text: str, report: MathValidationReport) -> str:
    if not text or not text.strip():
        return text

    original = text
    text = _normalize_dollar_delimiters(text)
    text = _fix_matrix_row_separators(text)
    text = _wrap_bare_matrix_environments(text)
    text = _wrap_orphan_latex_fragments(text)
    text = _promote_inline_matrices_to_display(text)
    text = _collapse_adjacent_inline_math(text)

    delimiter_errors = _validate_delimiters(text)
    matrix_errors = _validate_matrix_row_separators(text)
    orphan_warnings = _find_orphan_commands(text)

    for message in delimiter_errors:
        report.errors.append(f"{field_name}: {message}")
    for message in matrix_errors:
        report.errors.append(f"{field_name}: {message}")
    for message in orphan_warnings:
        report.warnings.append(f"{field_name}: {message}")

    if text != original and not delimiter_errors:
        report.warnings.append(f"{field_name}: LaTeX sanitized for xelatex export.")

    return text


def _normalize_dollar_delimiters(text: str) -> str:
    text = DOLLAR_DISPLAY_RE.sub(lambda match: f"\\[\n{match.group(1).strip()}\n\\]", text)
    text = DOLLAR_INLINE_RE.sub(lambda match: f"\\({match.group(1).strip()}\\)", text)
    return text


def _fix_matrix_row_separators(text: str) -> str:
    def replacer(match: re.Match[str]) -> str:
        env = match.group(1)
        body = match.group(2)
        body = re.sub(r"([^\\])\\(\s*\n)", r"\1\\\\\2", body)
        body = re.sub(r"([^\\])\\(\s*$)", r"\1\\\\\2", body, flags=re.MULTILINE)
        return f"\\begin{{{env}}}{body}\\end{{{env}}}"

    return MATRIX_ENV_RE.sub(replacer, text)


def _wrap_bare_matrix_environments(text: str) -> str:
    placeholders = _extract_math_placeholders(text)

    def wrap_matrix(match: re.Match[str]) -> str:
        block = match.group(0).strip()
        return f"\\[\n{block}\n\\]"

    protected = placeholders.protected_text
    protected = MATRIX_ENV_RE.sub(wrap_matrix, protected)
    return placeholders.restore(protected)


def _wrap_orphan_latex_fragments(text: str) -> str:
    placeholders = _extract_math_placeholders(text)
    protected = placeholders.protected_text

    replacements: list[tuple[int, int, str]] = []

    for pattern in (LATEX_COMMAND_RE, SUBSCRIPT_RE):
        for match in pattern.finditer(protected):
            if _inside_placeholder(protected, match.start()):
                continue
            if match.group(0).startswith("\\begin"):
                continue
            if "<<MATHBLOCK" in match.group(0):
                continue
            fragment = match.group(0).strip()
            replacements.append((match.start(), match.end(), f"\\({fragment}\\)"))

    for start, end, replacement in sorted(replacements, reverse=True):
        protected = protected[:start] + replacement + protected[end:]

    return placeholders.restore(protected)


def _promote_inline_matrices_to_display(text: str) -> str:
    def replacer(match: re.Match[str]) -> str:
        content = match.group(1)
        if not MATRIX_ENV_RE.search(content):
            return match.group(0)

        parts: list[str] = []
        cursor = 0
        for matrix_match in MATRIX_ENV_RE.finditer(content):
            before = content[cursor:matrix_match.start()].strip()
            if before:
                parts.append(f"\\({before}\\)")
            parts.append(f"\\[\n{matrix_match.group(0).strip()}\n\\]")
            cursor = matrix_match.end()
        tail = content[cursor:].strip()
        if tail:
            parts.append(f"\\({tail}\\)")
        return "\n\n".join(parts)

    return INLINE_MATH_RE.sub(replacer, text)


def _collapse_adjacent_inline_math(text: str) -> str:
    return re.sub(r"\\\)\s*\\\(", " ", text)


class _MathPlaceholders:
    def __init__(self) -> None:
        self._values: dict[str, str] = {}
        self.protected_text = ""

    def add(self, value: str) -> str:
        key = f"<<MATHBLOCK{len(self._values)}>>"
        self._values[key] = value
        return key

    def restore(self, text: str) -> str:
        for key, value in self._values.items():
            text = text.replace(key, value)
        return text


def _extract_math_placeholders(text: str) -> _MathPlaceholders:
    placeholders = _MathPlaceholders()

    def hide_display(match: re.Match[str]) -> str:
        return placeholders.add(match.group(0))

    def hide_inline(match: re.Match[str]) -> str:
        return placeholders.add(match.group(0))

    protected = DISPLAY_MATH_RE.sub(hide_display, text)
    protected = INLINE_MATH_RE.sub(hide_inline, protected)
    placeholders.protected_text = protected
    return placeholders


def _inside_placeholder(text: str, index: int) -> bool:
    prefix = text.rfind("<<MATHBLOCK", 0, index)
    if prefix == -1:
        return False
    suffix = text.find(">>", prefix)
    return suffix != -1 and suffix >= index


def _validate_delimiters(text: str) -> list[str]:
    errors: list[str] = []

    inline_open = text.count("\\(")
    inline_close = text.count("\\)")
    if inline_open != inline_close:
        errors.append(
            f"Unbalanced inline math delimiters: found {inline_open} '\\(' and {inline_close} '\\)'."
        )

    display_open = text.count("\\[")
    display_close = text.count("\\]")
    if display_open != display_close:
        errors.append(
            f"Unbalanced display math delimiters: found {display_open} '\\[' and {display_close} '\\]'."
        )

    stripped = _strip_math_regions(text)
    if re.search(r"\\\(|\\\)", stripped):
        errors.append("Stray inline math delimiters remain outside valid math blocks.")
    if re.search(r"\\\[|\\\]", stripped):
        errors.append("Stray display math delimiters remain outside valid math blocks.")

    return errors


def _validate_matrix_row_separators(text: str) -> list[str]:
    errors: list[str] = []
    for match in MATRIX_ENV_RE.finditer(text):
        body = match.group(2)
        if re.search(r"[^\\]\\(?!\s*\\|\s*$)", body):
            errors.append(
                "Invalid matrix row separator detected; rows must end with \\\\ inside pmatrix/bmatrix environments."
            )
    return errors


def _find_orphan_commands(text: str) -> list[str]:
    stripped = _strip_math_regions(text)
    warnings: list[str] = []
    if LATEX_COMMAND_RE.search(stripped):
        warnings.append("LaTeX command found outside math delimiters after sanitization.")
    if SUBSCRIPT_RE.search(stripped):
        warnings.append("Subscript notation found outside math delimiters after sanitization.")
    return warnings


def _strip_math_regions(text: str) -> str:
    text = DISPLAY_MATH_RE.sub("", text)
    text = INLINE_MATH_RE.sub("", text)
    return text
