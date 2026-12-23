"""Print the embedder endpoint's state and the end of its server logs, for debugging."""
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

ENDPOINT = "skillbridge-embedder"
TAIL_CHARS = 6000


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    ep = w.serving_endpoints.get(ENDPOINT)
    entity = ep.config.served_entities[0]
    print("endpoint ready:", ep.state.ready, "| entity:", entity.name, "| entity state:", entity.state)
    logs = w.serving_endpoints.logs(ENDPOINT, entity.name).logs or ""
    print("----- last part of server logs -----")
    print(logs[-TAIL_CHARS:])


if __name__ == "__main__":
    main()