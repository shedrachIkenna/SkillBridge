"""Spike: Pull 20 UK job ads from adzuna and save them as a raw JSON"""

import json 
import os 
from pathlib import Path

import httpx
from dotenv import load_dotenv


URL = "https://api.adzuna.com/v1/api/jobs/gb/search/1"
OUT = Path("data/raw/adzuna_sample.json")

def fetch_ads(what: str, n: int = 20) -> dict:
    """Return Adzuna's raw search response for onr page of UK ads"""

    params = {
        "app_id": os.environ["ADZUNA_APP_ID"],
        "app_key": os.environ["ADZUNA_APP_KEY"],
        "what": what,
        "results_per_page": n,
    }

    resp = httpx.get(URL, params=params, timeout=30)
    if resp.status_code != 200:
        raise SystemExit(f"Adzuna returned HTTP {resp.status_code}") 
    return resp.json()

def main() -> None:
    load_dotenv()
    data = fetch_ads("data")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2))
    print("total matches in UK:", data.get("count"))
    for ad in data.get("results", []):
        company = ad.get("company", {}).get("display_name")
        print(f"{ad.get('title')} | {company} | predicted={ad.get('salary_is_predicted')}")


if __name__ == "__main__":
    main()