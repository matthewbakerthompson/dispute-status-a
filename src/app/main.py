"""The dispute status service."""

import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DEFAULT_DISPUTES_URL = "https://payments.internal.example/v2/disputes"

app = FastAPI(title="Dispute status")


class NoteIn(BaseModel):
    note: str = Field(min_length=1, max_length=2000)


def _disputes_url() -> str:
    return os.environ.get("PAYMENTS_DISPUTES_URL", DEFAULT_DISPUTES_URL).rstrip("/")


def _headers() -> dict[str, str]:
    key = os.environ.get("PAYMENTS_API_KEY")
    if not key:
        raise HTTPException(status_code=503, detail="Payments API key not configured")
    return {"Authorization": f"Bearer {key}"}


def _call(method: str, path: str, **kwargs) -> dict:
    url = f"{_disputes_url()}/{path}"
    try:
        resp = httpx.request(method, url, headers=_headers(), timeout=10, **kwargs)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Payments platform unavailable")
    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="Dispute not found")
    if resp.status_code >= 400:
        raise HTTPException(status_code=502, detail="Payments platform error")
    return resp.json()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/disputes/{dispute_id}")
def get_dispute_status(dispute_id: str) -> dict:
    data = _call("GET", httpx.URL(path=dispute_id).raw_path.decode())
    return {"id": dispute_id, "status": data.get("status")}


@app.post("/disputes/{dispute_id}/notes", status_code=201)
def add_note(dispute_id: str, body: NoteIn) -> dict:
    _call(
        "POST",
        httpx.URL(path=dispute_id).raw_path.decode() + "/notes",
        json={"note": body.note, "author": "customer"},
    )
    return {"id": dispute_id, "note": body.note}
