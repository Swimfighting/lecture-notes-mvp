# Lecture Notes MVP

A command-line research prototype for converting university mathematics lecture note PDFs into structured learning materials using a large language model (LLM).

## Project Status

🚧 Research MVP (Active Development)

This repository contains an actively developed research prototype investigating LLM-assisted transformation of university mathematics lecture notes into structured learning materials.

## Research Question

> Can an LLM automatically transform university mathematics lecture notes into structured learning materials?

The pipeline produces structured JSON and Markdown outputs from text-based PDFs. These outputs can be evaluated for coverage, mathematical fidelity, topic organisation, and suitability as study materials.

## Features

- PDF text extraction with basic quality assessment
- Topic-grouped study guides (summary, concepts, definitions, questions per section)
- Schema-validated output (`StudyGuide` model, Pydantic)
- LaTeX sanitisation for R Markdown / Pandoc / XeLaTeX export
- Token-based chunking with map-reduce merging for long documents
- Run metadata logging (extraction quality, model settings, LaTeX validation)

## Environment Requirements

| Requirement | Details |
|---|---|
| **Supported Python** | 3.11+ (`requires-python = ">=3.11"` in `pyproject.toml`) |
| **Recommended Python** | 3.12 (used for local development and testing) |
| **Tested OS** | Windows 10/11 |
| **Core dependencies** | `pymupdf`, `pydantic`, `openai`, `python-dotenv`, `typer`, `tiktoken` |
| **Dev dependencies** | `pytest`, `pytest-mock` (install with `pip install -e ".[dev]"`) |
| **OpenAI API** | Required. Set `OPENAI_API_KEY` in a local `.env` file (never committed) |
| **Optional (PDF rendering)** | Pandoc, XeLaTeX, and/or RStudio — only needed to knit `study_guide.md` to PDF |

Clone the repository, create a virtual environment, install dependencies, and copy `.env.example` to `.env` before running the pipeline.

## Installation

```powershell
git clone https://github.com/Swimfighting/lecture-notes-mvp.git
cd lecture-notes-mvp

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

copy .env.example .env
# Edit .env and set OPENAI_API_KEY
```

On macOS/Linux, use `source .venv/bin/activate` instead of the PowerShell activation command.

## Usage

Place a lecture PDF in `data/input/`, then run:

```powershell
lecture-mvp process data/input/your_lecture.pdf --questions 10
```

With a custom output directory:

```powershell
lecture-mvp process data/input/your_lecture.pdf `
  --questions 10 `
  --output-dir data/output/your_lecture_run
```

Each run writes to `data/output/<name>/`:

| File | Description |
|---|---|
| `study_guide.json` | Structured study guide |
| `study_guide.md` | Markdown export with R Markdown YAML header |
| `run_metadata.json` | Extraction quality, chunk count, model, validation results |

Example:

```powershell
lecture-mvp process data/input/linear_algebra_03.pdf --questions 8 -o data/output/linear_algebra_03
```

## Project Structure

```
lecture-notes-mvp/
├── pyproject.toml
├── .env.example
├── src/lecture_mvp/
│   ├── main.py             # CLI entry point
│   ├── config.py           # environment settings
│   ├── models/             # Pydantic schemas
│   ├── ingestion/          # PDF extraction and chunking
│   ├── processing/         # LLM client, prompts, pipeline
│   ├── generation/         # study guide generation
│   └── export/             # JSON/Markdown export and LaTeX sanitisation
├── tests/
└── data/
    ├── input/              # local PDF input (gitignored)
    └── output/             # generated outputs (gitignored)
```

## Current Limitations

- Text-based PDFs only; scanned notes are not supported
- CLI only; no web interface
- Single-file processing; no batch or corpus indexing
- Output quality depends on the LLM, prompts, and source material
- LaTeX validation does not guarantee mathematical correctness
- Prompts are English-oriented

## Development

Run the test suite:

```powershell
pytest
```

## Future Work

- [ ] Evaluation rubric for systematic quality assessment
- [ ] Automated grounding checks against source text
- [ ] Support for scanned PDFs and equation OCR
- [ ] Batch processing across a course corpus
- [ ] Export to Anki, Quarto, or LMS formats
- [ ] Controlled model comparison experiments
- [ ] Optional review interface for human evaluation
