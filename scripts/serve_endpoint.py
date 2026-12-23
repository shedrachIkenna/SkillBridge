"""Create the serving endpoint for the registered embedder, or report its status if it exists."""
from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound
from databricks.sdk.service.serving import EndpointCoreConfigInput, ServedEntityInput
from dotenv import load_dotenv

ENDPOINT = "skillbridge-embedder"
UC_NAME = "workspace.skillbridge.embedder"
VERSION = "1"


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    try:
        w.serving_endpoints.get(ENDPOINT)
        print("endpoint exists, checking status")
    except NotFound:
        entity = ServedEntityInput(
            entity_name=UC_NAME,
            entity_version=VERSION,
            workload_size="Small",
            scale_to_zero_enabled=True,
        )
        w.serving_endpoints.create(
            name=ENDPOINT,
            config=EndpointCoreConfigInput(name=ENDPOINT, served_entities=[entity]),
        )
        print("endpoint creation started (this takes 10 to 30 minutes)")
    ep = w.serving_endpoints.get(ENDPOINT)
    print("ready:", ep.state.ready, "| config update:", ep.state.config_update)


if __name__ == "__main__":
    main()