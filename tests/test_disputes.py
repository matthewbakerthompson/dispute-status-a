import httpx
import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("PAYMENTS_API_KEY", "test-key")


def patch_upstream(monkeypatch, handler):
    transport = httpx.MockTransport(handler)
    real = httpx.Client

    def factory(**kw):
        return real(transport=transport, **kw)

    monkeypatch.setattr(main.httpx, "Client", factory)


def test_status(monkeypatch):
    def h(req):
        assert req.headers["authorization"] == "Bearer test-key"
        assert req.url.path == "/v2/disputes/d1"
        return httpx.Response(200, json={"status": "open", "secret": "x"})

    patch_upstream(monkeypatch, h)
    r = client.get("/disputes/d1")
    assert r.status_code == 200
    assert r.json() == {"id": "d1", "status": "open"}


def test_not_found(monkeypatch):
    patch_upstream(monkeypatch, lambda req: httpx.Response(404))
    assert client.get("/disputes/d1").status_code == 404


def test_bad_id():
    assert client.get("/disputes/a%2e%2e").status_code == 404


def test_add_note(monkeypatch):
    def h(req):
        assert req.url.path == "/v2/disputes/d1/notes"
        return httpx.Response(200, json={})

    patch_upstream(monkeypatch, h)
    r = client.post("/disputes/d1/notes", json={"note": "hello"})
    assert r.status_code == 201


def test_empty_note():
    assert client.post("/disputes/d1/notes", json={"note": ""}).status_code == 422


def test_missing_key(monkeypatch):
    monkeypatch.delenv("PAYMENTS_API_KEY")
    assert client.get("/disputes/d1").status_code == 503
