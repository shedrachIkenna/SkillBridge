"""Skill extraction from CV text: reply parsing (the Claude call comes next)."""
import json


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