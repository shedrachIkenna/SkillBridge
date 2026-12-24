"""Deploy the backend to a Hugging Face Docker Space: files and secrets (never prints a secret)."""
import os
import shutil
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import HfApi

SPACE = "Shedrach/skillbridge-api"
FILES = ["Dockerfile", "pyproject.toml", "uv.lock", "data/processed/job_embeddings_v2.parquet"]
SECRETS = {  # Space secret name -> name in local .env
    "ANTHROPIC_API_KEY": "ANTHROPIC_API_KEY",
    "DATABRICKS_HOST": "DATABRICKS_HOST",
    "DATABRICKS_TOKEN": "DATABRICKS_TOKEN_SPACE",
}
README = """---
title: SkillBridge API
sdk: docker
app_port: 8000
pinned: false
---
SkillBridge backend: POST a CV PDF to /match and get the 10 closest UK job ads.
Source: https://github.com/shedrachIkenna/SkillBridge
"""


def stage(folder: Path) -> None:
    """Copy only what the Dockerfile needs into folder."""
    for name in FILES:
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(name, folder / name)
    shutil.copytree("src", folder / "src", ignore=shutil.ignore_patterns("__pycache__"))
    (folder / "README.md").write_text(README)


def main() -> None:
    load_dotenv()
    api = HfApi()
    api.create_repo(SPACE, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    for key, env_name in SECRETS.items():
        api.add_space_secret(SPACE, key, os.environ[env_name])
    with tempfile.TemporaryDirectory() as tmp:
        stage(Path(tmp))
        api.upload_folder(repo_id=SPACE, folder_path=tmp, repo_type="space",
                          commit_message="Deploy backend")
    print(f"deployed: https://huggingface.co/spaces/{SPACE}")


if __name__ == "__main__":
    main()