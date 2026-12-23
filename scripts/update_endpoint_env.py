"""Restart the embedder endpoint with single thread settings."""
from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import ServedEntityInput

ENDPOINT = "skillbridge-embedder"
UC_NAME = "workspace.skillbridge.embedder"
ENV = {
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "TOKENIZERS_PARALLELISM": "false",
    "PYTHONFAULTHANDLER": "1",
}


def main() -> None:
    """Send a new config: same model version, plus environment variables."""
    load_dotenv()
    w = WorkspaceClient()
    entity = ServedEntityInput(
        entity_name=UC_NAME,
        entity_version="2",
        workload_size="Small",
        scale_to_zero_enabled=True,
        environment_vars=ENV,
    )
    w.serving_endpoints.update_config(ENDPOINT, served_entities=[entity])
    print("update started; watch the Serving page until it is Ready")


if __name__ == "__main__":
    main()