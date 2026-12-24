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

## Live API

Base URL: `https://shedrach-skillbridge-api.hf.space` (FastAPI docs at `/docs`)

```bash
curl -s https://shedrach-skillbridge-api.hf.space/health
# {"status":"ok","jobs":4838}

curl -s -F "file=@your_cv.pdf" https://shedrach-skillbridge-api.hf.space/match
```

`POST /match` returns the skills found in the CV and the 10 closest UK job ads:

```json
{
  "skills": ["Molecular biology", "assay development", "qPCR", "ELISA", "..."],
  "matches": [
    {"title": "Applications Scientist, mRNA", "company": "...", "location": "Oxford, Oxfordshire",
     "salary_min": null, "salary_max": null, "salary_is_predicted": null,
     "url": "https://www.adzuna.co.uk/jobs/land/ad/...", "score": 0.524}
  ]
}
```

| Status | Meaning |
|---|---|
| 200 | Matches returned (or an empty list and a message if no hard skills were found) |
| 400 | Not a readable PDF, or a scanned CV with no text |
| 413 | PDF larger than 5 MB |
| 502 | Skill extraction failed; try again |
| 503 | The embedding model is waking up from idle (about 1 to 2 minutes); retry after `Retry-After` seconds |

Privacy: the CV is processed in memory and never stored or logged. Its text is sent to the Claude API
(Anthropic) to extract skills; only the skill list is sent to the embedding model.

Deploy: `uv run python scripts/deploy_space.py` (needs `HF_TOKEN` and `DATABRICKS_TOKEN_SPACE` in `.env`).

Privacy: the CV is processed in memory and never stored or logged. Its text is sent to the Claude API
(Anthropic) to extract skills; only the skill list is sent to the embedding model.

Deploy: `uv run python scripts/deploy_space.py` (needs `HF_TOKEN` and `DATABRICKS_TOKEN_SPACE` in `.env`).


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