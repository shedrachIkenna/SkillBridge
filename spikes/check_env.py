"""Check that every key in .env.example is set in .env, without printing values."""
import os
from pathlib import Path

from dotenv import load_dotenv


def required_keys(example: Path) -> list[str]:
    """Return the variable names listed in .env.example."""
    lines = example.read_text().splitlines()
    return [ln.split("=")[0] for ln in lines if ln and not ln.startswith("#")]


def main() -> None:
    load_dotenv()
    keys = required_keys(Path(".env.example"))
    if not keys:
        raise SystemExit("No keys found in .env.example. Is the file saved?")
    for key in keys:
        status = "set" if os.getenv(key) else "MISSING"
        print(f"{key}: {status}")


if __name__ == "__main__":
    main()