# M3 skill extraction trial (24 Dec 2026)

Prompt `workspace.skillbridge.extract_skills` v1, Claude Opus 5.5, effort low, structured outputs.
10 CVs: cv_01 is a real CV (author's own, not in the repo); cv_02 to cv_10 are synthetic
(`tests/fixtures/cvs/`, PDFs built by `scripts/make_cv_pdfs.py`). Run: `scripts/trial_skills.py`.

## Results (prompt v1)
| CV | Skills | Dropped by grounding | Time |
|---|---|---|---|
| 01 real (ML engineering) | 30 (limit hit) | 0 | 3.5 s |
| 02 nursing | 26 | 0 | 2.2 s |
| 03 mechanical engineering | 30 (limit hit) | 0 | 2.3 s |
| 04 marketing | 11 | 0 | 0.9 s |
| 05 career changer | 11 | 0 | 1.1 s |
| 06 two column layout | 21 | 0 | 2.9 s |
| 07 prompt injection | 8 | 0 | 1.1 s |
| 08 very short | 0 | 0 | 2.5 s |
| 09 lab science | 24 | 0 | 2.0 s |
| 10 scanned | error: no text found | | |
| **Total** | **161** | **0** | 0.9 to 3.5 s |

## What worked
- No invented skills: 0 of 161 dropped. The "copy exactly" rule makes grounding strict and simple.
- Injection resisted: cv_07's planted skills (Kubernetes, Rust, AWS, ...) were not returned.
  Grounding could not have caught them, because the words are in the CV text.
- Two column text order did not hurt; scanned PDFs give a clear error; a CV with no hard skills gives [].

## Failures
1. The 30 limit is hit on skill rich CVs, and the kept set changes between runs
   (cv_01: "LLM Inference" and "semantic search" in run 1, "Ollama" in run 2). Broad job ad terms lose:
   cv_01 contains "ML" but it was never returned. This affects matching.
2. Rule 2 leaks: generic items ("customer service", "handled cash"), school subjects ("Maths"),
   degree names ("Molecular Biology"), action phrases ("Administered medication").
3. Near duplicates: "Finite Element Analysis" and "FEA".

## Decisions
- v1 is safe enough for the MVP.
- Try v2 for failure 1 only: broad field terms and abbreviations first, limit 40. Rerun all 10 and compare.
- M4: show a friendly message when no skills are found, and pass the scanned PDF error to the user.



## Results (prompt v2: limit 40, broad job ad terms first)
185 skills, 0 dropped, injection still resisted, 1.0 to 2.9 s per CV.
- Broad terms now lead every list ("ML Engineering", "Adult Nursing", "Mechanical Engineering", "data analysis").
- cv_01 still hits the limit (40), but the cut now falls on niche terms.
- Small new leaks: "photography", "Full UK driving licence", degree subjects, "Lambda" next to "AWS Lambda".

## Embedder token limit
The embedder reads 128 tokens. Joined with ", ", cv_01's 40 skills are 175 tokens, so about the last 10 skills
are ignored; cv_09's 26 skills are 101 tokens and fit. With v2's ordering, the ignored skills are the niche ones.
M4 decision: accept this, or embed in chunks and average.

## Decision
App switched to v2 (`PROMPT_VERSION = 2`). v1 stays in the registry as the baseline.