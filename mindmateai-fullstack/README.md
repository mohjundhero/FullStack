# MindMateAI

A full-stack classroom demo that helps students find one manageable next step when schoolwork feels overwhelming. Choose a topic, get a short exercise, and reopen the saved check-in after a refresh.

This is the **local school demo**, not the hosted Cloudflare AI chat. It works without accounts, API keys, outside services, or a hosted database. Keep this demo on localhost: check-ins use predictable IDs and there is no user authentication or authorization.

| Directory | Role |
| --- | --- |
| [frontend/](frontend/) | React + Vite landing page and check-in UI |
| [backend/](backend/) | FastAPI endpoints, exercise catalog, and SQLite persistence |
| [HAPPY_PATH.md](HAPPY_PATH.md) | Demo steps, launch commands, schema, and API contract |

## Run locally

Requires **Node.js 22.12+** and **Python 3.12**. From the repository root on macOS/Linux:

```bash
npm --prefix frontend ci
npm --prefix frontend run build
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
backend/.venv/bin/python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. FastAPI serves both the built frontend and the API. Open **http://127.0.0.1:8000/docs** to try the backend routes interactively. On Windows, replace `backend/.venv/bin/python` with `backend\.venv\Scripts\python.exe`.

FastAPI creates `backend/data/app.db` on first startup. Neither the database nor generated dependencies are committed.

## Development

For React hot reload, leave FastAPI running and run `npm --prefix frontend run dev` in a second terminal. Open **http://localhost:5173**. Vite forwards `/api` calls to FastAPI.

## Tests

```bash
backend/.venv/bin/python -m pip install -r backend/requirements-dev.txt
(cd backend && .venv/bin/python -m unittest discover -s tests -v)
npm --prefix frontend run build
```

## School submission

This monorepo is a convenient combined copy. It does not replace the two separate GitHub repository links if the assignment requires them.
