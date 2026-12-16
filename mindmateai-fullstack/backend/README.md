# MindMateAI check-in backend

FastAPI and SQLite power the anonymous student check-in in the MindMateAI school demo. The API stores only a predefined topic, an ID and a UTC timestamp. It does not collect names, free-text responses or conversations.

## Run locally

Requires Python 3.12. From this `backend/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The app creates `data/app.db` and the table at startup if missing. The database and its SQLite sidecar files are ignored by Git. For development, run Vite separately; its proxy sends `/api/*` to this local server. If React has already been built, this server also serves the frontend directly; see the [root README](../README.md).

## Verify the Happy Path in Swagger UI

1. Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
2. Open **POST /check-ins**, click **Try it out**, enter `{"topic":"exam_stress"}`, and click **Execute**.
3. Check that the response is **201 Created** and includes an ID, a timestamp and **Make a five-minute revision plan**.
4. Open **GET /check-ins/{id}** and click **Try it out**. Paste that ID and click **Execute**; it should return the same record (**200 OK**).
5. Optionally restart the backend and repeat the GET to show that SQLite persisted the record.

Other allowed topics: `homework_overload` and `getting_started`. Invalid topics and unexpected data return **422**; an unknown ID returns **404**. The GET route is for the local demo. This app is not intended for public production hosting or collection of personal information.

## Database

`check_ins(id INTEGER PRIMARY KEY, topic TEXT NOT NULL, created_at TEXT NOT NULL)`. A SQL CHECK constraint restricts `topic` to the three supported options. Exercises come from a fixed catalog in the backend.

## Automated tests

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests use a temporary database and verify database auto-creation, persistence after restart, allowed topics and invalid inputs.
