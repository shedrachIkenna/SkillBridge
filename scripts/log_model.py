"""Log the embedder to Databricks MLflow and register it in Unity Catalog."""
import os

os.environ["MLFLOW_LOG_UV_FILES"] = "false"  # package only our pinned requirements

import mlflow  # noqa: E402
from databricks.sdk import WorkspaceClient  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from skillbridge.model_spec import package_kwargs  # noqa: E402

UC_NAME = "workspace.skillbridge.embedder"


def main() -> None:
    load_dotenv()
    mlflow.set_tracking_uri("databricks")
    mlflow.set_registry_uri("databricks-uc")
    user = WorkspaceClient().current_user.me().user_name  # used in the path, never printed
    mlflow.set_experiment(f"/Users/{user}/skillbridge-embedder")

    with mlflow.start_run(run_name="embedder-v1"):
        info = mlflow.pyfunc.log_model(name="embedder", registered_model_name=UC_NAME, **package_kwargs())

    print("run id:", info.run_id)
    print("registered:", UC_NAME, "version", info.registered_model_version)


if __name__ == "__main__":
    main()