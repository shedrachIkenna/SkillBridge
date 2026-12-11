"""Run inside a Databricks notebook: can serverless compute reach these hosts?"""

import urllib.error
import urllib.request

HOSTS = {
    "control (PyPI)": "https://pypi.org/simple/",
    "Adzuna API": "https://api.adzuna.com/v1/api/jobs/gb/search/1",
    "Anthropic API": "https://api.anthropic.com/v1/messages",
    "Hugging Face": "https://huggingface.co/api/models/sentence-transformers/paraphrase-MiniLM-L3-v2",
}

def check(url: str) -> str:
    """Return 'reachable (HTTP n)' or 'Blocked (reason)' """
    try: 
        with urllib.request.urlopen(url, timeout=15) as resp:
            return f"reachable (HTTP {resp.status})"
    except urllib.error.HTTPError as e:
        return f"reachable (HTTP {e.code})"
    except Exception as e:
        return f"BLOCKED ({type(e).__name__}: {e})"

for name, url in HOSTS.items():
    print(f"{name}: {check(url)}")