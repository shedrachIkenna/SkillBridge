import httpx
import pytest

from skillbridge.embed_client import EndpointWarming, embed_remote


@pytest.fixture(autouse=True)
def fake_env(monkeypatch):
    monkeypatch.setenv("DATABRICKS_HOST", "https://example.cloud.databricks.com/")
    monkeypatch.setenv("DATABRICKS_TOKEN", "test-token")


def client_for(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_returns_predictions_and_sends_token():
    def handler(request):
        assert request.headers["Authorization"] == "Bearer test-token"
        assert request.url.path == "/serving-endpoints/skillbridge-embedder/invocations"
        return httpx.Response(200, json={"predictions": [[0.1, 0.2]]})
    assert embed_remote(["Python"], client_for(handler)) == [[0.1, 0.2]]


@pytest.mark.parametrize("status", [503, 504])
def test_unavailable_means_warming(status):
    with pytest.raises(EndpointWarming):
        embed_remote(["x"], client_for(lambda r: httpx.Response(status)))


def test_timeout_means_warming():
    def handler(request):
        raise httpx.ReadTimeout("slow", request=request)
    with pytest.raises(EndpointWarming):
        embed_remote(["x"], client_for(handler))


def test_other_errors_are_not_warming():
    with pytest.raises(RuntimeError, match="HTTP 401"):
        embed_remote(["x"], client_for(lambda r: httpx.Response(401)))