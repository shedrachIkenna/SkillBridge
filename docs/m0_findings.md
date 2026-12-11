# M0 findings (tested 11 Dec 2026)

## Free Edition check 1: outbound internet from serverless notebooks
Source: spikes/outbound_check.py, run in a serverless notebook, no keys sent.
| Host | Result |
|---|---|
| PyPI (control) | reachable, HTTP 200 |
| Adzuna API | reachable, HTTP 400 (no key) |
| Anthropic API | reachable, HTTP 405 (GET on a POST route) |
| Hugging Face | reachable, HTTP 200 |
Docs say outbound access is limited to trusted domains (list not published).
Not tested: serving endpoints may have different network rules, so model weights
ship inside the logged model in M2.

## Free Edition check 2: serving endpoints
Docs (updated 16 Nov 2026): "Limits on the number of active endpoints", no number.
No GPU serving, no custom models for batch inference.
Serving page: <what you saw>
Answer: to be tested in M2 by serving the embedder, then trying a second endpoint.

## Other limits that affect the plan
- Batch embed ads in a notebook with MLflow, not through the endpoint.
- Over the fair use quota, compute shuts down for the day: the app needs a clear error.
- Non-commercial use only. Inactive accounts may be deleted.

## Adzuna data notes (20 ad sample)
- Descriptions are cut to 500 characters: embeddings use title plus excerpt.
- salary_is_predicted is the string "0" or "1": convert to bool in M1.
- salary_min is present even on predicted salaries: only the flag tells real from estimated.
- what=data matches company names: fetch by category, dedupe on title, company, location.
- 14 of 20 ads had a real salary (too small a sample to trust).