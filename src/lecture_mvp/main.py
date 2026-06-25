from pathlib import Path

import typer

from lecture_mvp.config import get_settings
from lecture_mvp.processing.pipeline import run_pipeline

app = typer.Typer(
    no_args_is_help=True,
    help="Transform mathematics lecture note PDFs into structured study guides.",
)


@app.command("process")
def process_command(
    pdf_path: Path = typer.Argument(..., help="Path to the lecture notes PDF"),
    output_dir: Path = typer.Option(
        None,
        "--output-dir",
        "-o",
        help="Directory for generated files (defaults to data/output/<pdf-stem>)",
    ),
    questions: int = typer.Option(
        10,
        "--questions",
        "-q",
        min=1,
        max=30,
        help="Number of practice questions to generate",
    ),
) -> None:
    """Extract text from a PDF and generate a structured study guide."""
    if not pdf_path.exists():
        typer.secho(f"PDF not found: {pdf_path}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    if output_dir is None:
        output_dir = Path("data/output") / pdf_path.stem

    settings = get_settings()
    result = run_pipeline(
        pdf_path=pdf_path,
        output_dir=output_dir,
        num_questions=questions,
        settings=settings,
    )

    quality = result.extraction_quality
    typer.echo(f"Extraction quality: {quality['status']}")
    typer.echo(f"Chunks processed: {result.chunk_count}")
    typer.echo(f"Study guide written to: {result.output_dir}")
    typer.echo(f"  - {result.output_dir / 'study_guide.json'}")
    typer.echo(f"  - {result.output_dir / 'study_guide.md'}")


if __name__ == "__main__":
    app()
