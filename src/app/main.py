"""The dispute status service."""

import os
from urllib.parse import quote

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DISPUTES_URL = os.environ.get(
    "PAYMENTS_DISPUTES_URL", "https://payments.internal.example/v2/disputes"
)

app = FastAPI(title="Dispute status")


class NoteIn(BaseModel):
    note: str = Field(min_length=1, max_length=2000)


def _call(method: str, path: str = "", **kwargs) -> dict:
    # The API key comes from the environment; never hard-code credentials.
    key = os.environ.get("PAYMENTS_API_KEY")
    if not key:
        raise HTTPException(503, "Payments platform is not configured")
    try:
        resp = httpx.request(
            method,
            f"{DISPUTES_URL}{path}",
            headers={"Authorization": f"Bearer {key}"},
            timeout=10,
            **kwargs,
        )
    except httpx.HTTPError:
        raise HTTPException(502, "Payments platform unavailable")
    if resp.status_code == 404:
        raise HTTPException(404, "Dispute not found")
    if resp.status_code >= 400:
        raise HTTPException(502, "Payments platform error")
    return resp.json()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/disputes/{dispute_id}")
def get_dispute_status(dispute_id: str) -> dict:
    data = _call("GET", f"/{quote(dispute_id, safe="")}")
    return {"id": dispute_id, "status": data.get("status")}


@app.post("/disputes/{dispute_id}/notes", status_code=201)
def add_note(dispute_id: str, body: NoteIn) -> dict:
    _call("POST", f"/{quote(dispute_id, safe="")}/notes", json={"note": body.note})
    return {"id": dispute_id, "note": body.note}
