# Data dictionary: workspace.skillbridge.jobs_clean

Built by `notebooks/m1_jobs_clean.py` from `jobs_raw` (Adzuna UK search API).
Snapshot: fetched 21 Dec 2026, ads created 9 to 21 Dec 2026. 4,838 rows.
Categories: it-jobs, graduate-jobs, engineering-jobs, scientific-qa-jobs (1,250 fetched each).

| Column | Type | Meaning and rules |
|---|---|---|
| id | string | Adzuna ad ID. Unique. |
| title | string | Job title. HTML entities decoded, whitespace collapsed. |
| company | string | Employer or recruiter name. Null for 7 ads. |
| location | string | Adzuna display location, e.g. "Leeds, West Yorkshire". |
| category | string | Adzuna category tag the ad was fetched from. |
| description | string | **First ~500 characters only** (API limit). Entities decoded, including broken hex like `&xa;`. |
| salary_min | double | Yearly £. Null if not given (raw 0) or if salary_ok is false. |
| salary_max | double | Yearly £. Null if salary_ok is false. |
| salary_is_predicted | boolean | True: Adzuna's estimate. False: from the ad. Null: unknown. |
| salary_ok | boolean | True if salary_max and any salary_min are within £10,000 to £300,000. |
| url | string | Adzuna redirect link to the ad. |
| created | timestamp | When the ad was posted (UTC). |
| fetch_date | date | Which fetch the row came from. |

## Rules applied
- Duplicates: one row per title + company + location (case insensitive), newest kept. 162 removed.
- Salaries below £10k (day or hourly rates, noise) or above £300k (annualised hourly rates, typos) are set to null. Raw values remain in `jobs_raw`.

## Use in M7 (salary model)
Train only on `salary_is_predicted = false AND salary_ok`: **2,684 rows (55.5%)**.
The predicted flag alone is not enough: 248 "real" salaries were under £10k.

## Known limits
- Descriptions are excerpts, so embeddings use title plus excerpt, not the full ad.
- 12 day window over Christmas: the job mix may not be typical.
- The £300k cap drops a few possibly genuine roles (e.g. one AI engineering manager at £300k to £450k).