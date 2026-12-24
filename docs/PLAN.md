# SkillBridge Project Plan

Dec 8, 2026 · @Shedrach Ikenna Nwali

## Overview

The MVP goes live on **24 January 2027**, after six weekly milestones. Feature work follows from February to mid May 2027.

**What SkillBridge is.** A web app where a student uploads a CV and gets the UK job ads that best match their skills, ranked by meaning rather than keywords.

**What the MVP includes.** One complete path, working end to end for real users:

1. Upload a CV (PDF).
2. An LLM pulls out the skills, using a prompt kept in the MLflow prompt registry.
3. The MiniLM embedding model, served from a Databricks endpoint, turns the skills into a vector.
4. The backend finds the 10 closest job ads by cosine similarity.
5. The frontend shows each job with title, company, location, salary if listed, and a link.

**What the MVP leaves out.** The salary model, skill gap explanations, the full evaluation suite, the nightly pipeline and monitoring. Each is a later milestone.

**Assumptions.**

- About 12 hours a week alongside the MSc, more over the Christmas break.
- Databricks Free Edition, Adzuna free developer API, and one LLM API.
- Each milestone ends with a deliverable you can show someone. If it is not finished, the next milestone does not start.

**How to use this plan.** Tick tasks as you go. The deliverable line under each milestone is the test for done.

## Timeline at a glance

&#91;embedded content: SkillBridge milestones · 13 milestones, MVP gate at M5\]

M0 to M6 build and test the MVP; the dashed line marks launch. M7 to M12 add features on a live product.

## Phase 1: MVP (8 Dec 2026 to 7 Feb 2027)

Seven milestones take SkillBridge from an empty repo to real users. The launch gate is M5.

### M0. Setup and scope lock (8 to 13 Dec)

Goal: every outside service works before any real code is written.

- [ ] Create the GitHub repo with a uv project, README, `.gitignore` and `.env.example`
- [ ] Open a Databricks Free Edition workspace and create the catalog schema `skillbridge`
- [ ] Register for Adzuna API keys and pull 20 UK ads by hand
- [ ] Get an LLM key and make one test call
- [ ] Check two Free Edition limits: how many serving endpoints can be active, and whether notebooks can reach Adzuna and the LLM
- [ ] Write the one page MVP scope (copy from the Overview) and pin it in the README

**Deliverable:** repo with a `spikes/` folder holding one working call each to Adzuna, the LLM and Databricks, plus the written answer to both Free Edition checks.

### M1. Job data slice (14 to 20 Dec)

Goal: a clean table of real UK job ads.

- [ ] Write `fetch_jobs.py`: pull 2,000 to 5,000 ads from graduate, IT, data and engineering categories
- [ ] Save raw JSON, then upload it to a Unity Catalog volume
- [ ] Clean in a notebook: remove duplicates, strip HTML, keep title, company, location, description, salary, the salary estimate flag, URL, date
- [ ] Write `jobs_raw` and `jobs_clean` tables
- [ ] Write a short data dictionary for `jobs_clean`

**Deliverable:** `skillbridge.jobs_clean` table with row count, share of ads with a real salary, and the data dictionary in the repo.

### M2. Embedding endpoint (21 Dec to 3 Jan)

Goal: MiniLM served as a live endpoint. Two weeks because of Christmas.

- [x] Download `paraphrase-MiniLM-L3-v2` and save it with `save_pretrained`
- [x] Write the PyFunc class with `load_context` and `predict`, using mean pooling that skips padding through the attention mask
- [x] Write a test: your vectors match the `sentence-transformers` library with cosine similarity above 0.999
- [x] Log with an input example, register as `skillbridge.embedder` (version 2 is served: version 1 used CUDA torch and segfaulted on the CPU endpoint, see `docs/m0_findings.md`)
- [x] Serve on CPU with scale to zero
- [x] Batch embed all ads into `job_embeddings`, then export them as a Parquet file

**Deliverable:** live endpoint answering a test request, passing test, registered model version 2, and `job_embeddings` table. Done 23 Dec 2026.

### M3. Skill extraction (4 to 10 Jan)

Goal: CV text in, clean skill list out.

- [x] Write prompt v1 in the MLflow prompt registry: CV text in, JSON list of skills out
- [x] Write `extract_skills(cv_text)` that loads the prompt by name and calls the LLM
- [x] Add PDF to text with `pypdf` and basic cleaning
- [x] Write a grounding check: every skill returned must appear in the CV text
- [x] Try it on 10 CVs: your own plus synthetic ones. Note the failures (v2 added: limit 40, job ad terms first; see `docs/m3_trial_notes.md`)

**Deliverable:** registered prompt (v1 baseline, v2 in use), `extract_skills` with unit tests, and a short note on the 10 test results. Done 24 Dec 2026.

### M4. Backend API (11 to 17 Jan)

Goal: one public endpoint that does the full match.

- [x] FastAPI app with `GET /health` and `POST /match` (PDF upload, returns the top 10 jobs)
- [x] Load job embeddings from the Parquet file into memory at start up
- [x] Call the embedding endpoint with the Databricks token from an environment variable, never in code
- [x] Delete the CV text after each request. Store nothing about the user
- [x] Return a clear error when the endpoint is still waking up from scale to zero
- [x] Deploy with Docker to Render or a Hugging Face Space

**Deliverable:** public API URL, a `curl` example in the README that returns 10 matches. Done 24 Dec 2026: https://shedrach-skillbridge-api.hf.space

### M5. Frontend and launch (18 to 24 Jan)

Goal: a page anyone can use. **This is the MVP gate.**

- [ ] Build the page (Next.js on Netlify, or Gradio if time is short): upload, loading state, results list
- [ ] Each result shows title, company, location, salary if listed, and a link to the ad
- [ ] Show a "warming up, about 1 to 2 minutes" message on the first slow request
- [ ] Add a privacy notice: what happens to the CV and that nothing is kept
- [ ] Add the Adzuna credit and link
- [ ] Test the full path from a phone and a laptop

**Deliverable:** public URL that works for someone who is not you. Gate: you can send the link to a classmate with no instructions.

### M6. Pilot with real users (25 Jan to 7 Feb)

Goal: learn what breaks and what people value.

- [ ] Recruit 5 to 10 classmates
- [ ] Short feedback form: were the matches relevant, what was missing, would you use it again
- [ ] Log request time and errors on the backend
- [ ] Fix the top 3 problems

**Deliverable:** one page pilot report with numbers (users, requests, error count, average response time) and the ranked list of what to build next.

## Phase 2: Features (8 Feb to 16 May 2027)

Six milestones add the rest of the course skills on top of the live MVP. Reorder M7 to M9 if the pilot report points elsewhere.

### M7. Salary model (8 to 28 Feb)

Goal: a salary estimate for every ad that has none, tested against Adzuna's own estimate.

- [ ] Build the training set from ads with a real salary only. Drop rows where the salary estimate flag is true
- [ ] Hold out 20% of ads as a test set before any training
- [ ] Baseline: TF IDF plus ridge regression, tracked with autolog
- [ ] Main model: gradient boosting, with a nested run per hyperparameter setting
- [ ] Register both in `skillbridge.salary_model`. Give the better one the alias `champion`, the other `challenger`
- [ ] Call Adzuna's salary estimate endpoint on the same test ads and compare mean absolute error in pounds
- [ ] Score all unpriced ads in batch and show them in the app labelled "estimate"

**Deliverable:** model card (data, metric, comparison with Adzuna, known weak spots), champion alias set, estimates live in the app. Report the result honestly even if Adzuna wins.

### M8. Skill gap explanations (1 to 14 Mar)

Goal: tell users why a job matched and what they are missing.

- [ ] Prompt v1 in the registry: CV skills and one job ad in, matched skills, missing skills and a two sentence note out
- [ ] Run it for the top 3 matches only, to keep cost and wait time down
- [ ] Add an expandable "why this match" panel in the frontend

**Deliverable:** explanations live for the top 3 results, prompt version recorded in each response for tracing.

### M9. Evaluation suite (15 Mar to 4 Apr)

Goal: prove prompt quality with numbers, not impressions.

- [ ] Label 30 to 50 CVs by hand with their true skills. Use synthetic CVs, or real ones only with written consent
- [ ] Scorers: `Correctness`, `Guidelines` (UK English, no visa or legal advice), and custom scorers for skill precision, skill recall, valid JSON and grounding
- [ ] Run `mlflow.genai.evaluate` on extraction prompt v1, write v2, run again, compare the two runs side by side
- [ ] Promote the winner and record why in the prompt's commit message
- [ ] Make it one command: `uv run eval.py`

**Deliverable:** evaluation report with a scores table for v1 and v2 and the promoted version live.

### M10. Nightly pipeline (5 to 18 Apr)

Goal: fresh jobs every day with no manual work.

- [ ] GitHub Action runs `fetch_jobs.py` each night and uploads to the volume
- [ ] Databricks job: clean, embed new ads, price unpriced ads, remove expired ads
- [ ] Backend reloads embeddings after each run
- [ ] Alert by email if a run fails

**Deliverable:** seven nights in a row of successful runs with no manual help, shown in the job history.

### M11. Feedback and monitoring (19 Apr to 2 May)

Goal: see how the app is used and whether matches are good.

- [ ] Thumbs up or down on each result, stored with job ID and prompt version only, never the CV
- [ ] Simple dashboard: requests per day, response time, error rate, share of thumbs up
- [ ] Add thumbs down cases to the evaluation set each month

**Deliverable:** dashboard link and four weeks of feedback data.

### M12. Write up and portfolio (3 to 16 May)

Goal: make the project easy for a hiring manager to judge in five minutes.

- [ ] Architecture diagram and README: what it does, how to run it, what each part shows
- [ ] Technical write up: decisions, the padding fix, salary model results, evaluation results, what failed
- [ ] Two minute demo video
- [ ] LinkedIn post and portfolio entry

**Deliverable:** published write up, video and updated portfolio.

## Risks and fallbacks

The biggest risk is Free Edition limits, so M0 checks them before anything is built.

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| Free Edition allows too few active endpoints | Medium | Serve embedder and salary model from one PyFunc, or run the salary model in batch only |
| Notebooks cannot reach Adzuna or the LLM | Low (tested 11 Dec 2026: reachable) | Fetch jobs outside Databricks with GitHub Actions; call the LLM from the backend, not from Databricks |
| Cold starts make the first request take minutes | High | Warming up message in the UI; accept it for the MVP |
| Adzuna rate limits cap the data | Medium | Fetch fewer categories, spread calls across nights |
| CVs are personal data under UK GDPR | Certain | Process in memory, store nothing, privacy notice, consent for any CV used in evaluation |
| Real user testing counts as MSc research | Unknown | Ask your supervisor before M6 whether ethics approval is needed |
| MSc deadlines eat project time | High | Milestones are small; slip the date, never cut the deliverable |
| LLM costs | Low | Small model, top 3 explanations only, cache by CV hash during a session |
| Adzuna free key is limited to 25 test calls | Certain (seen 22 Dec 2026) | MVP data already fetched; activate the API Access plan (500 calls/day, card required) before M10 |

## Working rules

- **Done means shown.** A milestone is done when its deliverable works for someone else, not when the code is written.
- **Weekly review, Sunday, 20 minutes.** Tick tasks, note what slipped and why, set next week's three tasks.
- **Scope control.** Any new idea during Phase 1 goes to a Later list in the README. Phase 1 adds nothing.
- **One branch per milestone.** Merge to `main` only when the deliverable is met, and tag it (`m0`, `m1`, ...).
- **Secrets.** Tokens and keys live in environment variables only. `.env` never enters Git.
