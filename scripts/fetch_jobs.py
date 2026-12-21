"""Fetch UK job ads from Adzuna by category and save them as JSON Lines."""
import argparse
import json
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from skillbridge.adzuna import fetch_category, parse_ad

CATEGORIES = ["it-jobs", "graduate-jobs", "engineering-jobs", "scientific-qa-jobs"]
OUT_DIR = Path("data/raw")


def write_jsonl(rows: list[dict], path: Path) -> None:
    """Write one JSON object per line."""
    with path.open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=25, help="pages of 50 ads per category")
    args = parser.parse_args()
    load_dotenv()

    raw: list[dict] = []
    for cat in CATEGORIES:
        ads = fetch_category(cat, pages=args.pages)
        print(f"{cat}: {len(ads)} ads")
        raw.extend(ads)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    write_jsonl(raw, OUT_DIR / f"adzuna_raw_{stamp}.jsonl")
    write_jsonl([parse_ad(a) for a in raw], OUT_DIR / f"adzuna_flat_{stamp}.jsonl")
    print(f"saved {len(raw)} ads to {OUT_DIR}")


if __name__ == "__main__":
    main()