# SkillBridge

Upload your CV and get UK job ads that match your skills by meaning, not keywords.

**Status:** M0 (setup) complete. MVP target: 24 January 2027. Full plan: [docs/PLAN.md](docs/PLAN.md).

## MVP scope (locked)
1. Upload a CV (PDF).
2. An LLM (Claude) extracts skills as JSON, using a prompt stored in the MLflow prompt registry.
3. A MiniLM embedding model, served from a Databricks endpoint, turns the skills into a vector.
4. A FastAPI backend finds the 10 closest job ads by cosine similarity.
5. The page shows each job's title, company, location, salary if listed, and a link.

**Not in the MVP:** salary model, skill gap explanations, evaluation suite, nightly pipeline, monitoring.

## Privacy
CVs are processed in memory and never stored or logged. Nothing about the user is kept.

## Run locally
Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

    uv sync
    cp .env.example .env   # then fill in your own keys
    uv run python spikes/check_env.py

## Repo layout
- `spikes/`: one working call each to Adzuna, Claude and Databricks, plus the outbound check
- `scripts/`: setup scripts (Unity Catalog schema)
- `docs/`: plan and M0 findings

## Later (ideas parked until after the MVP)
- (none yet)

## Credits
Job data from [Adzuna](https://www.adzuna.co.uk).