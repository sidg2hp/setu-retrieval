"""Composable local research and operations commands."""

import json
import runpy
from pathlib import Path

import typer

from setu.encoders import ROOT

app = typer.Typer(no_args_is_help=True, help="Setu retrieval experiments and local service")


@app.command()
def challenge_study(split: str, output: Path = ROOT / 'artifacts/reports/v02'):
    """Run frozen AI-authored diagnostics; dev must precede test."""
    from setu.challenge_study import run_challenge

    typer.echo(json.dumps(run_challenge(split, output)))


@app.command()
def challenge_review(output: Path = ROOT / 'data/challenge/review.csv'):
    """Export pending review with original passages; never auto-certify a human review."""
    from setu.challenge import export_challenge_review

    export_challenge_review(output)
    typer.echo(str(output))


@app.command()
def efficiency(output: Path = ROOT / 'artifacts/reports/v02/efficiency.json'):
    """Measure temporary PostgreSQL storage and warm exact ranking, excluding encoding."""
    from setu.efficiency import run_efficiency

    typer.echo(json.dumps(run_efficiency(output)))


@app.command()
def validate_data():
    """Check IDs, labels and split leakage without loading model weights."""
    from setu.data import load_dataset, validate_dataset

    data = load_dataset()
    validate_dataset(data)
    typer.echo(
        json.dumps(
            {
                "documents": len(data.documents),
                "queries": len(data.queries),
                "corpus_hash": data.corpus_hash,
                "human_reviewed": all(q.review_status == "human_reviewed" for q in data.queries),
            }
        )
    )


@app.command()
def review_export(output: Path = Path("data/review-test.csv")):
    """Export the test examples for explicit bilingual human review."""
    from setu.data import load_dataset
    from setu.review import export_review

    export_review([q for q in load_dataset().queries if q.split == "test"], output)
    typer.echo(str(output))


@app.command()
def prepare():
    """Build serving indexes without changing published research evidence."""
    from setu.ingestion import prepare_indexes

    typer.echo(json.dumps(prepare_indexes()))


@app.command()
def benchmark(split: str = "dev"):
    """Run dev or test. Test requires an already frozen development selection."""
    from setu.benchmark import run_research

    run_research(split)


@app.command()
def train(steps: int = typer.Option(40, min=1, max=1000), resume: bool = False):
    """Run bounded train-only adapter learning with two explicit negatives."""
    from setu.training import run_training

    typer.echo(json.dumps(run_training(steps, resume)))


@app.command()
def external(queries: int = typer.Option(100, min=1, max=350)):
    """Run the pinned MIRACL Hindi candidate-pool protocol."""
    from setu.external import run_external

    run_external(queries)


@app.command()
def seed():
    """Ingest complete, corpus-bound artifacts into an already migrated database."""
    runpy.run_path(str(ROOT / "scripts/seed.py"), run_name="__main__")


@app.command()
def serve(port: int = typer.Option(8765, min=1024, max=65535)):
    """Serve the API on loopback. Use the gateway configuration for hosting."""
    import uvicorn

    uvicorn.run("setu.api:app", host="127.0.0.1", port=port, access_log=False)


if __name__ == "__main__":
    app()
