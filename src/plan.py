"""Generate an AI-adoption roadmap from a structured intake."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

MODEL = "claude-sonnet-4-6"


@dataclass
class Initiative:
    name: str
    description: str
    quarter: str            # Q1 | Q2 | Q3 | Q4
    estimated_effort_weeks: int
    estimated_cost_low_usd: int
    estimated_cost_high_usd: int
    expected_impact: str    # quantitative if possible
    risks: list[str]
    tooling_shortlist: list[str]


@dataclass
class Roadmap:
    executive_summary: str
    quick_wins_30_days: list[Initiative]
    quarter_initiatives: list[Initiative]    # 4 quarters
    year_2_themes: list[str]
    risks_and_mitigations: list[dict]


PROMPT = """You build AI-adoption roadmaps for SMBs and mid-market companies.

Output STRICT JSON:
{
  "executive_summary": "<= 200 words",
  "quick_wins_30_days": [{Initiative}, ...],
  "quarter_initiatives": [{Initiative}, ...],   // ~4 per quarter, 16 total
  "year_2_themes": ["..."],
  "risks_and_mitigations": [{"risk": str, "mitigation": str}]
}

Initiative shape:
{
  "name": str,
  "description": str (1-2 sentences),
  "quarter": "Q1|Q2|Q3|Q4",
  "estimated_effort_weeks": int,
  "estimated_cost_low_usd": int,
  "estimated_cost_high_usd": int,
  "expected_impact": "quantitative when possible",
  "risks": [str],
  "tooling_shortlist": ["specific tools/vendors"]
}

Rules:
- Quick wins: things that pay back in <30 days. Max 3.
- Q1 must include foundational work (data inventory, AI policy).
- Don't recommend custom-trained models unless they have a specific data
  moat the prompt-engineering route can't capture.
- Cost ranges: be realistic. SMB: $5-50K/initiative. Mid-market: $50-500K.
- Tooling: pick 2-3 specific vendors per initiative; don't list 10.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate(*, intake: dict, api_key: str | None = None) -> Roadmap:
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = anthropic.Anthropic(api_key=api_key)

    intake_block = "\n".join(f"- {k}: {v}" for k, v in intake.items())
    user = f"## Intake\n{intake_block}"

    resp = client.messages.create(
        model=MODEL, max_tokens=6000,
        system=[{"type": "text", "text": PROMPT, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)

    def to_init(d: dict) -> Initiative:
        return Initiative(
            name=str(d.get("name", "")),
            description=str(d.get("description", "")),
            quarter=str(d.get("quarter", "Q1")),
            estimated_effort_weeks=int(d.get("estimated_effort_weeks", 0)),
            estimated_cost_low_usd=int(d.get("estimated_cost_low_usd", 0)),
            estimated_cost_high_usd=int(d.get("estimated_cost_high_usd", 0)),
            expected_impact=str(d.get("expected_impact", "")),
            risks=list(d.get("risks", []) or []),
            tooling_shortlist=list(d.get("tooling_shortlist", []) or []),
        )

    return Roadmap(
        executive_summary=str(data.get("executive_summary", "")),
        quick_wins_30_days=[to_init(d) for d in data.get("quick_wins_30_days", []) or []],
        quarter_initiatives=[to_init(d) for d in data.get("quarter_initiatives", []) or []],
        year_2_themes=list(data.get("year_2_themes", []) or []),
        risks_and_mitigations=list(data.get("risks_and_mitigations", []) or []),
    )
