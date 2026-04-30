"""ai-roadmap CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click
import yaml

from .plan import generate


@click.group()
def cli() -> None:
    """AI-adoption roadmap generator."""


@cli.command()
@click.option("--intake", type=click.Path(exists=True, path_type=Path), required=True,
               help="YAML intake (industry, headcount, current_ai_use, top_pain_points, budget)")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def build(intake: Path, out: Path) -> None:
    intake_data = yaml.safe_load(intake.read_text(encoding="utf-8"))
    rm = generate(intake=intake_data)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "executive_summary": rm.executive_summary,
        "quick_wins_30_days": [i.__dict__ for i in rm.quick_wins_30_days],
        "quarter_initiatives": [i.__dict__ for i in rm.quarter_initiatives],
        "year_2_themes": rm.year_2_themes,
        "risks_and_mitigations": rm.risks_and_mitigations,
    }
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
