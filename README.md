# ai-roadmap

AI-adoption roadmap generator for SMBs and mid-market companies. Takes
a structured intake (industry, headcount, current tooling, pain points,
budget); returns a prioritized 90-day + 1-year roadmap with cost
estimates, vendor shortlists, and risks.

## Pricing

- $499 one-shot roadmap (one company)
- $2,499 with 2 follow-up consult calls
- $9,999 with 90-day implementation oversight
- $25K+ ongoing CTO-as-a-service

vs the $25-100K mid-market firms charge for 4-week consulting engagements.

## Run

```powershell
cd C:\openclaw-products\ai-roadmap
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
$env:ANTHROPIC_API_KEY="sk-ant-..."

roadmap build --intake examples/saas-midmarket.yaml --out roadmap-2026.json
```

## Roadmap (meta!)

- [ ] PDF report generation
- [ ] Vendor-database integration (auto-shortlist current best-in-class)
- [ ] Annual refresh cron
- [ ] Buyer-facing intake web form
- [ ] Stakeholder-interview script generator
