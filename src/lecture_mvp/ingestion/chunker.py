import re

import tiktoken

from lecture_mvp.models import Chunk, ExtractedDocument


def _encoding_for_model(model: str) -> tiktoken.Encoding:
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        return tiktoken.get_encoding("cl100k_base")


def chunk_document(
    document: ExtractedDocument,
    *,
    model: str,
    chunk_size_tokens: int,
    chunk_overlap_tokens: int,
) -> list[Chunk]:
    encoding = _encoding_for_model(model)
    full_text = document.full_text

    if len(encoding.encode(full_text)) <= chunk_size_tokens:
        page_refs = sorted({page.number for page in document.pages if page.text.strip()})
        return [Chunk(index=0, text=full_text, page_refs=page_refs)]

    page_pattern = re.compile(r"\[Page (\d+)\]")
    sections = page_pattern.split(full_text)

    # Pattern split yields: [prefix, page_num, content, page_num, content, ...]
    page_blocks: list[tuple[int, str]] = []
    if sections and not sections[0].strip():
        sections = sections[1:]

    for index in range(0, len(sections) - 1, 2):
        page_number = int(sections[index])
        content = sections[index + 1].strip()
        if content:
            page_blocks.append((page_number, f"[Page {page_number}]\n{content}"))

    chunks: list[Chunk] = []
    current_text = ""
    current_pages: list[int] = []
    chunk_index = 0

    def flush_chunk() -> None:
        nonlocal chunk_index, current_text, current_pages
        if not current_text.strip():
            return
        chunks.append(
            Chunk(
                index=chunk_index,
                text=current_text.strip(),
                page_refs=sorted(set(current_pages)),
            )
        )
        chunk_index += 1
        current_text = ""
        current_pages = []

    for page_number, block in page_blocks:
        candidate = f"{current_text}\n\n{block}".strip() if current_text else block
        token_count = len(encoding.encode(candidate))

        if token_count <= chunk_size_tokens:
            current_text = candidate
            current_pages.append(page_number)
            continue

        if current_text:
            flush_chunk()
            overlap_text = _tail_overlap(current_text, encoding, chunk_overlap_tokens)
            current_text = f"{overlap_text}\n\n{block}".strip() if overlap_text else block
            current_pages = [page_number]
        else:
            # Single page exceeds chunk size; hard-split by tokens.
            tokens = encoding.encode(block)
            start = 0
            while start < len(tokens):
                end = min(start + chunk_size_tokens, len(tokens))
                piece = encoding.decode(tokens[start:end])
                chunks.append(
                    Chunk(index=chunk_index, text=piece, page_refs=[page_number])
                )
                chunk_index += 1
                start = end - chunk_overlap_tokens if end < len(tokens) else end
            current_text = ""
            current_pages = []

    if current_text.strip():
        flush_chunk()

    return chunks


def _tail_overlap(text: str, encoding: tiktoken.Encoding, overlap_tokens: int) -> str:
    if overlap_tokens <= 0 or not text:
        return ""
    tokens = encoding.encode(text)
    if len(tokens) <= overlap_tokens:
        return text
    return encoding.decode(tokens[-overlap_tokens:])
