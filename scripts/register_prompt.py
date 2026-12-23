"""Register a prompt template file in the MLflow prompt registry (Unity Catalog)."""
import sys
from pathlib import Path

import mlflow
from dotenv import load_dotenv

NAME = "workspace.skillbridge.extract_skills"


def main() -> None:
    """Usage: register_prompt.py <template file> "<commit message>"."""
    path, message = Path(sys.argv[1]), sys.argv[2]
    template = path.read_text()
    if "{{cv_text}}" not in template:
        raise SystemExit("template is missing the {{cv_text}} variable")
    load_dotenv()
    mlflow.set_tracking_uri("databricks")
    mlflow.set_registry_uri("databricks-uc")
    v = mlflow.genai.register_prompt(
        name=NAME, template=template, commit_message=message,
        tags={"source_file": path.name},
    )
    print(f"registered {NAME} version {v.version}")


if __name__ == "__main__":
    main()