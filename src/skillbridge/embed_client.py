"""Call the Databricks embedding endpoint over HTTPS (no Databricks SDK needed)."""
import os

import httpx

ENDPOINT = "skillbridge-embedder"
TIMEOUT_S = 30.0


class EndpointWarming(RuntimeError):
    """The endpoint is scaled to zero and starting up; retry in 1 to 2 minutes."""


def _post(client: httpx.Client, texts: list[str]) -> list[list[float]]:
    url = f"{os.environ['DATABRICKS_HOST'].rstrip('/')}/serving-endpoints/{ENDPOINT}/invocations"
    headers = {"Authorization": f"Bearer {os.environ['DATABRICKS_TOKEN']}"}
    try:
        resp = client.post(url, headers=headers, json={"dataframe_records": [{"text": t} for t in texts]})
    except httpx.TimeoutException:
        raise EndpointWarming("embedding endpoint is waking up") from None
    if resp.status_code in (503, 504):
        raise EndpointWarming("embedding endpoint is waking up")
    if resp.status_code != 200:
        raise RuntimeError(f"embedding endpoint returned HTTP {resp.status_code}")
    return resp.json()["predictions"]


def embed_remote(texts: list[str], client: httpx.Client | None = None) -> list[list[float]]:
    """Return one vector per text from the serving endpoint."""
    if client is not None:
        return _post(client, texts)
    with httpx.Client(timeout=TIMEOUT_S) as own:
        return _post(own, texts)