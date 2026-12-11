# AGENTS.md

## Project

- A Python 3.12 service built with FastAPI.
- Code lives in `src/app/`. The app object is `app` in `src/app/main.py`.
- Tests live in `tests/` and run with pytest.

## Commands

- Install: `pip install -r requirements.txt`
- Test: `pytest`
- Run: `uvicorn app.main:app --app-dir src --reload`

## Conventions

- Add or update tests with every change.
- Keep the health check at `GET /health` working.
