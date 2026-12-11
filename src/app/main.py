"""The dispute status service."""

from fastapi import FastAPI

app = FastAPI(title="Dispute status")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
