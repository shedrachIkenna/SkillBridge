"""Run skill extraction on every PDF in a folder and print a summary (local only, nothing saved)."""
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from skillbridge.cv import pdf_to_text
from skillbridge.skills import PROMPT_VERSION, extract_skills, ground, load_prompt


def main() -> None:
    """Usage: trial_skills.py [folder] [prompt version]"""
    load_dotenv()
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data/cvs")
    version = int(sys.argv[2]) if len(sys.argv) > 2 else PROMPT_VERSION
    prompt = load_prompt(version)
    print(f"prompt version {version}")
    total_skills = total_dropped = 0
    for pdf in sorted(folder.glob("*.pdf")):
        try:
            text = pdf_to_text(pdf.read_bytes())
        except ValueError as err:
            print(f"\n{pdf.name}: {err}")
            continue
        start = time.time()
        kept, dropped = ground(extract_skills(text, prompt=prompt), text)
        total_skills += len(kept) + len(dropped)
        total_dropped += len(dropped)
        print(f"\n{pdf.name} | {len(text)} chars | {time.time() - start:.1f}s "
              f"| {len(kept)} kept, {len(dropped)} dropped")
        print("  kept:   ", kept)
        print("  dropped:", dropped)
    print(f"\nTOTAL: {total_skills} skills returned, {total_dropped} dropped")


if __name__ == "__main__":
    main()