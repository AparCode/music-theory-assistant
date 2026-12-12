"""Offline tests for the token backend. No network calls or real API keys."""

import httpx
import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client():
    return TestClient(main.app)


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_token_without_api_key_returns_500(client, monkeypatch):
    monkeypatch.delenv("ASSEMBLYAI_API_KEY", raising=False)
    resp = client.get("/token")
    assert resp.status_code == 500
    assert resp.json()["detail"] == "API key not configured"


def _mock_assemblyai(monkeypatch, handler):
    """Route the backend's httpx.AsyncClient through a fake transport."""
    real_client = httpx.AsyncClient

    def fake_client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real_client(*args, **kwargs)

    monkeypatch.setattr(main.httpx, "AsyncClient", fake_client)


def test_token_success_passes_through(client, monkeypatch):
    monkeypatch.setenv("ASSEMBLYAI_API_KEY", "test-key")
    seen = {}

    def handler(request):
        seen["url"] = request.url
        seen["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"token": "temp-token"})

    _mock_assemblyai(monkeypatch, handler)
    resp = client.get("/token")

    assert resp.status_code == 200
    assert resp.json() == {"token": "temp-token"}
    assert seen["auth"] == "Bearer test-key"
    assert seen["url"].host == "agents.assemblyai.com"
    assert seen["url"].params["expires_in_seconds"] == "300"
    assert seen["url"].params["max_session_duration_seconds"] == "3600"


def test_token_upstream_failure_returns_502(client, monkeypatch):
    monkeypatch.setenv("ASSEMBLYAI_API_KEY", "test-key")
    _mock_assemblyai(monkeypatch, lambda request: httpx.Response(401))
    resp = client.get("/token")
    assert resp.status_code == 502
    assert resp.json()["detail"] == "Failed to mint token"


def test_cors_allows_github_pages(client):
    resp = client.get("/health", headers={"Origin": "https://aparcode.github.io"})
    assert resp.headers.get("access-control-allow-origin") == "https://aparcode.github.io"
