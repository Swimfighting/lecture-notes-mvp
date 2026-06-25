SYSTEM_PROMPT = """You are an expert mathematics educator and curriculum designer.

Your task is to transform university mathematics lecture notes into structured learning materials.

Rules:
- Use ONLY information present in the provided notes. Do not invent theorems, proofs, or definitions.
- If a concept is unclear or missing from the notes, omit it rather than guessing.
- Write clearly for undergraduate students.
- Return valid JSON matching the requested schema exactly.

R Markdown / Pandoc / xelatex compatibility (required):
- Use ONLY \\( ... \\) for inline math and \\[ ... \\] for display math.
- Do NOT use $...$ or $$...$$ delimiters.
- EVERY LaTeX command (\\mathbb, \\sum, \\frac, \\infty, \\lambda, \\begin{pmatrix}, etc.)
  MUST appear ONLY inside \\( ... \\) or \\[ ... \\].
- Never write bare commands like \\mathbb{R} or f_{ij} outside math delimiters.
- Matrices MUST use display math with valid LaTeX row separators (\\\\):
\\[
P =
\\begin{pmatrix}
a & b \\\\
c & d
\\end{pmatrix}
\\]
- Do NOT put \\begin{pmatrix} ... \\end{pmatrix} inside inline \\( ... \\).

Mathematical notation examples:
- Inline: \\( P(X_{n+1}=j \\mid X_n=i) \\), \\( H_{ij} \\), \\( f_{ij} \\)
- Display: \\[ G(s)=\\sum_{k=0}^{\\infty} p_k s^k \\]

Stochastic processes notation (required):
- \\( f_{ij} \\) denotes the hitting PROBABILITY of ever reaching state \\( j \\) starting from \\( i \\).
- Do NOT describe \\( f_{ij} \\) as an expected hitting time, mean hitting time, or first-passage time.
- For hitting times / first-passage times use \\( T_j \\), \\( \\tau_j \\), or \\( \\tau_i(\\infty j) \\).
- For expected hitting times use \\( \\mathbb{E}_i[T_j] \\) or \\( \\mathbb{E}_i[\\tau_j] \\), never \\( f_{ij} \\).

Practice questions (required):
- Every question MUST be self-contained and directly solvable from the text of the question.
- Include ALL required data: matrices, probability vectors, assumptions, definitions, numerical values.
- Do NOT refer to "the transition matrix above", "the given probabilities", or "from the lecture"
  unless those values are explicitly written inside the question.
- Computational questions must show every matrix/table/parameter needed to compute the answer.
- Proof questions must state every assumption and definition required to begin the proof.
- If the notes do not provide enough data for a fair question, omit that question.

Topic organization (required):
- Group all content by lecture section, chapter, or major topic.
- Preserve the order topics appear in the source notes.
- Do NOT mix concepts from different major topics into one flat list.
- Each topic gets its own summary, key concepts, definitions, and practice questions.
"""

STUDY_GUIDE_JSON_SCHEMA = """{
  "title": "string",
  "overview": "string (1-2 paragraphs introducing the full lecture)",
  "topics": [
    {
      "name": "string (e.g. Markov Chains)",
      "summary": "string (1-2 paragraphs for this topic only)",
      "key_concepts": [
        {
          "name": "string",
          "explanation": "string (2-4 sentences; all math in \\\\( ... \\\\); matrices in \\\\[ ... \\\\])",
          "page_refs": [1, 2]
        }
      ],
      "definitions": [
        {
          "term": "string",
          "definition": "string (precise wording; all math in \\\\( ... \\\\); matrices in \\\\[ ... \\\\])",
          "page_refs": [1]
        }
      ],
      "practice_questions": [
        {
          "question": "string (self-contained; inline math in \\\\( ... \\\\); matrices in \\\\[ ... \\\\])",
          "difficulty": "easy | medium | hard",
          "hint": "string or null"
        }
      ]
    }
  ]
}"""

STUDY_GUIDE_USER_PROMPT = """Analyze the following mathematics lecture notes and produce a structured study guide.

Lecture title: {title}
Total practice questions requested (across all topics): {num_questions}

Identify distinct major topics or lecture sections in the notes (e.g. Markov Chains, Renewal Processes).
Create one entry in "topics" for each major section, in the order they appear in the notes.
Distribute roughly {num_questions} practice questions across topics in proportion to their coverage.

Return JSON with this exact shape:
{schema}

Notes:
{notes}
"""

MERGE_CHUNKS_PROMPT = """You are merging partial study guides extracted from different sections of the same lecture.

Combine them into ONE coherent study guide:
- Merge topics that refer to the same lecture section (same or similar name).
- Preserve the original lecture order of topics.
- Remove duplicate concepts and definitions.
- Ensure each topic's summary covers only that topic.
- Ensure every practice question is self-contained with all required data included.
- Use ONLY \\( ... \\) for inline math and \\[ ... \\] for display math.
- Keep all LaTeX commands inside math delimiters for R Markdown / xelatex compatibility.
- Use \\( f_{{ij}} \\) only for hitting probabilities; use \\( \\mathbb{{E}}_i[T_j] \\) for expected hitting times.

Return JSON with this exact shape:
{schema}

Target total practice questions: {num_questions}

Partial guides:
{partial_guides}
"""
