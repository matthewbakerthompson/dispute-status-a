import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("PAYMENTS_API_KEY", "test-key")


def fake(monkeypatch, status=200, payload=None, calls=None):
    def request(method, url, **kw):
        if calls is not None:
            calls.append((method, url, kw))
        return httpx.Response(status, json=payload or {})

    monkeypatch.setattr(httpx, "request", request)


def test_get_status(monkeypatch):
    calls = []
    fake(monkeypatch, payload={"status": "open", "secret": "x"}, calls=calls)
    r = client.get("/disputes/d1")
    assert r.json() == {"id": "d1", "status": "open"}
    assert calls[0][1].endswith("/v2/disputes/d1")
    assert calls[0][2]["headers"]["Authorization"] == "Bearer test-key"


def test_not_found(monkeypatch):
    fake(monkeypatch, status=404)
    assert client.get("/disputes/nope").status_code == 404


def test_add_note(monkeypatch):
    calls = []
    fake(monkeypatch, status=201, calls=calls)
    r = client.post("/disputes/d1/notes", json={"note": "hello"})
    assert r.status_code == 201
    assert calls[0][0] == "POST" and calls[0][1].endswith("/d1/notes")


def test_empty_note_rejected(monkeypatch):
    fake(monkeypatch)
    assert client.post("/disputes/d1/notes", json={"note": ""}).status_code == 422


def test_missing_key(monkeypatch):
    monkeypatch.delenv("PAYMENTS_API_KEY")
    assert client.get("/disputes/d1").status_code == 503


def test_upstream_error(monkeypatch):
    fake(monkeypatch, status=500)
    assert client.get("/disputes/d1").status_code == 502
