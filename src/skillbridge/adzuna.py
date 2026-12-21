"""Small client for the Adzuna UK jobs API"""

import os 
import httpx 
import time 

BASE = "https://api.adzuna.com/v1/api/jobs/gb"

def _auth() -> dict[str, str]:
    """Return the Adzuna credentials from the environment"""
    return {"app_id": os.environ["ADZUNA_APP_ID"], "app_key": os.environ["ADZUNA_APP_KEY"]}

def get_json(path: str, params: dict | None = None) -> dict:
    """GET an Adzuna endpoint. Errors show only the status code, never the URL (it holds the key)"""
    resp = httpx.get(f"{BASE}/{path}", params={**_auth(), **(params or {})}, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"Adzuna {path} returned HTTP {resp.status_code}")
    return resp.json() 

def list_categories() -> dict[str, str]:
    """Return {tag: label} for every UK job category"""
    data = get_json("categories")
    return {c["tag"]: c["label"] for c in data["results"]}


_PREDICTED = {"1": True, "0": False}


def parse_ad(ad: dict) -> dict:
    """Flatten one raw Adzuna ad into the fields we keep. HTML is cleaned later."""
    return {
        "id": str(ad["id"]),
        "title": ad.get("title"),
        "company": (ad.get("company") or {}).get("display_name"),
        "location": (ad.get("location") or {}).get("display_name"),
        "category": (ad.get("category") or {}).get("tag"),
        "description": ad.get("description"),
        "salary_min": ad.get("salary_min"),
        "salary_max": ad.get("salary_max"),
        "salary_is_predicted": _PREDICTED.get(str(ad.get("salary_is_predicted"))),
        "url": ad.get("redirect_url"),
        "created": ad.get("created"),
    }


def fetch_category(category: str, pages: int, per_page: int = 50, pause: float = 3.0) -> list[dict]:
    """Fetch up to pages * per_page raw ads from one category, newest first"""
    ads: list[dict] = [] 
    for page in range(1, pages + 1):
        params = {"category": category, "results_per_page": per_page, "sort_by": "date"}
        results = get_json(f"search/{page}", params).get("results", [])
        ads.extend(results)
        if len(results) < per_page:
            break
        time.sleep(pause)
    return ads 