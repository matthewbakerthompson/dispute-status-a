"""The dispute status service."""

import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DISPUTES_URL = os.environ.get(
    "PAYMENTS_DISPUTES_URL", "https://payments.internal.example/v2/disputes"
)

app = FastAPI(title="Dispute status")


class NoteIn(BaseModel):
    note: str = Field(min_length=1, max_length=2000)


def _client() -> httpx.Client:
    key = os.environ.get("PAYMENTS_API_KEY")
    if not key:
        raise HTTPException(status_code=503, detail="Payments API not configured")
    return httpx.Client(headers={"Authorization": f"Bearer {key}"}, timeout=10)


def _call(method: str, suffix: str, **kwargs) -> dict:
    # Dispute ids are path segments; refuse anything that could alter the path.
    try:
        with _client() as client:
            resp = client.request(method, f"{DISPUTES_URL}{suffix}", **kwargs)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Payments platform unavailable")
    if resp.status_code == 404:
        raise HTTPException(status_code=404, detail="Dispute not found")
    if resp.status_code >= 400:
        raise HTTPException(status_code=502, detail="Payments platform error")
    return resp.json()


def _check_id(dispute_id: str) -> None:
    if not dispute_id.replace("-", "").replace("_", "").isalnum():
        raise HTTPException(status_code=404, detail="Dispute not found")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/disputes/{dispute_id}")
def get_dispute_status(dispute_id: str) -> dict:
    _check_id(dispute_id)
    data = _call("GET", f"/{dispute_id}")
    return {"id": dispute_id, "status": data.get("status")}


@app.post("/disputes/{dispute_id}/notes", status_code=201)
def add_note(dispute_id: str, body: NoteIn) -> dict:
    _check_id(dispute_id)
    _call("POST", f"/{dispute_id}/notes", json={"note": body.note})
    return {"id": dispute_id, "note": body.note}
