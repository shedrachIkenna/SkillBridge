"""Check that the MLflow prompt registry works with Unity Catalog on Free Edition."""
import mlflow
from dotenv import load_dotenv

NAME = "workspace.skillbridge.registry_check"


def main() -> None:
    """Register a tiny prompt, load it back, and fill in its variable."""
    load_dotenv()
    mlflow.set_tracking_uri("databricks")
    mlflow.set_registry_uri("databricks-uc")

    v = mlflow.genai.register_prompt(
        name=NAME,
        template="Say hello to {{name}}.",
        commit_message="registry check",
    )
    print("registered version:", v.version)

    p = mlflow.genai.load_prompt(f"prompts:/{NAME}/{v.version}")
    print("template :", p.template)
    print("formatted:", p.format(name="SkillBridge"))


if __name__ == "__main__":
    main()