"""Skill extraction from CV text: Claude call, reply parsing and grounding check."""
import json
import re
from functools import lru_cache
from typing import Any

import anthropic
import mlflow

MODEL = "claude-opus-5-5"
PROMPT_NAME = "workspace.skillbridge.extract_skills"
PROMPT_VERSION = 1

SCHEMA = {
    "type": "object",
    "properties": {"skills": {"type": "array", "items": {"type": "string"}}},
    "required": ["skills"],
    "additionalProperties": False,
}

def parse_skills(reply: str) -> list[str]:
    """Turn the model's JSON reply into a list of unique, tidy skills."""
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        raise ValueError("model reply is not valid JSON") from None
    skills = data.get("skills") if isinstance(data, dict) else None
    if not isinstance(skills, list) or not all(isinstance(s, str) for s in skills):
        raise ValueError("model reply has no list of skill strings")
    seen: set[str] = set()
    clean: list[str] = []
    for skill in skills:
        skill = " ".join(skill.split())
        if skill and skill.lower() not in seen:
            seen.add(skill.lower())
            clean.append(skill)
    return clean

@lru_cache(maxsize=4)
def load_prompt(version: int = PROMPT_VERSION) -> Any:
    """Load one prompt version from the registry, once per process per version."""
    mlflow.set_tracking_uri("databricks")
    mlflow.set_registry_uri("databricks-uc")
    return mlflow.genai.load_prompt(f"prompts:/{PROMPT_NAME}/{version}")


def extract_skills(cv_text: str, client: Any = None, prompt: Any = None) -> list[str]:
    """Ask Claude for the skills in a CV and return them as a clean list."""
    client = client or anthropic.Anthropic()
    prompt = prompt or load_prompt()
    resp = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": prompt.format(cv_text=cv_text)}],
    )
    if resp.stop_reason != "end_turn":
        raise RuntimeError(f"model stopped early: {resp.stop_reason}")
    return parse_skills("".join(b.text for b in resp.content if b.type == "text"))

def _squeeze(text: str) -> str:
    """Lower case and collapse all whitespace (including line breaks) to single spaces."""
    return " ".join(text.split()).lower()


def ground(skills: list[str], cv_text: str) -> tuple[list[str], list[str]]:
    """Split skills into those found in the CV as whole words, and those not found."""
    cv = _squeeze(cv_text)
    kept: list[str] = []
    dropped: list[str] = []
    for skill in skills:
        pattern = r"(?<!\w)" + re.escape(_squeeze(skill)) + r"(?!\w)"
        (kept if re.search(pattern, cv) else dropped).append(skill)
    return kept, dropped