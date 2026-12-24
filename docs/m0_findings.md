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
Serving page: no custom endpoints (table empty; the 9 Databricks-owned endpoints are only visible via the API). 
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

## Serverless compute notes (docs updated 23 Nov 2026)
- DBFS is limited: use Unity Catalog volumes (/Volumes/workspace/skillbridge/...).
- Working directory not guaranteed: use absolute paths in notebooks.
- %pip installs last one session: every notebook starts with a pinned %pip cell.
- No compute env vars: the M10 job needs secrets or job parameters for keys.
- Serverless versions (11 Dec 2026): python 3.12.3, mlflow-skinny 3.12.0 (full mlflow not installed), pandas 2.3.3, databricks-sdk 0.122.0, torch and transformers not installed.
- Pins for M2: mlflow==3.12.0, pandas==2.3.3; torch and transformers to be chosen and pinned in M2.



## M2 findings: embedding endpoint (tested 23 Dec 2026)
- Endpoints run on x86_64 Linux; serverless notebooks run on aarch64 (ARM) Linux.
- Plain `torch==2.16.0` on Linux installs the CUDA build (about 3 GB of nvidia libs).
- That CUDA build segfaults on the CPU endpoint at the first predict, inside
  `torch.cuda.is_current_stream_capturing` (called by transformers when building the attention mask).
  The same model worked in an ARM notebook, so a notebook test does not prove the endpoint works.
- Fix: model requirements use `--extra-index-url https://download.pytorch.org/whl/cpu`
  and `torch==2.16.0+cpu`. The endpoint build can reach that index. Served as model version 2.
- Cold start from zero: about 1.5 min. The Databricks SDK read timeout is 60 s,
  so the first request after idle fails. M4 needs a longer timeout and a "warming up" state.
- Warm request: about 0.2 s for 3 texts. Endpoint vectors match local (cosine 1.0).
- Debug method: set `PYTHONFAULTHANDLER=1` in the served entity's `environment_vars`;
  a segfault then prints the Python stack in the endpoint logs.
- Error text "model server has crashed ... maximum request limit" can mean a real crash:
  check the logs for SIGSEGV before assuming a cold start.


## M4 findings: backend (tested 24 Dec 2026)
- On a cold start the endpoint's REST URL holds the request open (no 503); the backend gives up after 30 s
  and returns 503 with Retry-After: 60. The request still wakes the endpoint.
- mlflow-skinny 3.12.0 can load prompts from the Unity Catalog registry, so the backend does not need full MLflow.
- Do not switch a local venv from full mlflow to mlflow-skinny: uninstalling mlflow deletes skinny's files
  (same folder). Fresh installs, as in Docker, are fine.
- Backend image: about 440 MB of packages (pyarrow is the largest), no torch. Built on HF's x86 servers.
- The Space uses its own Databricks token (DATABRICKS_TOKEN_SPACE). Renew it before it expires.