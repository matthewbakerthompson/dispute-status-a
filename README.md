# Dispute status service

Card dispute services for the mobile banking app, owned by the card servicing team.

Python 3.12 and FastAPI. See `AGENTS.md` for how to build, test and run it.

## Configuration

- `PAYMENTS_API_KEY` (required): API key for the payment platform. Never commit it.
- `PAYMENTS_DISPUTES_URL` (optional): defaults to `https://payments.internal.example/v2/disputes`.

## Endpoints

- `GET /disputes/{id}` – current dispute status.
- `POST /disputes/{id}/notes` – body `{"note": "..."}` adds a customer note.
