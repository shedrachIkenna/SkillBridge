"""Small client for the Adzuna UK jobs API"""

import os 
import httpx 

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


