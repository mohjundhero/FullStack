# Happy Path: from exam stress to a revision plan

**Product:** MindMateAI helps students facing school pressure find a manageable next step. This classroom demo has one core flow and no accounts, chatbot or voice dependencies.

## Demo scenario

1. Open the landing page. Read what MindMateAI does and select **Start a check-in**.
2. Select **Exam stress**, then click **Get my exercise**.
3. The React app sends the selected topic to FastAPI. The API inserts it into SQLite and returns a short exercise.
4. The page shows **Make a five-minute revision plan**, its instructions and a saved confirmation.
5. Refresh, return to **Student check-in**, and select **Reopen last check-in**. The app fetches the same record from SQLite and shows the same exercise.

## Core data

FastAPI creates `data/app.db` and the table if they do not exist. Git ignores the database.

| Column | SQLite type | Purpose |
| --- | --- | --- |
| `id` | `INTEGER PRIMARY KEY` | Generated check-in identifier |
| `topic` | `TEXT NOT NULL` | Fixed code: `exam_stress`, `homework_overload`, or `getting_started` |
| `created_at` | `TEXT NOT NULL` | ISO 8601 UTC timestamp |

Only these fields are stored in the `check_ins` table. The backend attaches an exercise from its catalog; no names, messages or accounts are stored. The browser remembers the last numeric ID on that device for this local demo.

## API contract

The browser requests `/api/…` on its own origin. In development, Vite’s proxy removes `/api` and forwards the request to FastAPI. In the built, single-server demo, FastAPI serves the React files and exposes the same routes under `/api`.

| FastAPI route | Request | Success | Other statuses |
| --- | --- | --- | --- |
| `POST /check-ins` | JSON `{"topic":"exam_stress"}` | `201`, check-in JSON | `422` for invalid input |
| `GET /check-ins/{id}` | Integer ID in path | `200`, same check-in shape | `404` if missing; `422` for invalid ID |
| `GET /health` | No body | `200`, `{"status":"ok"}` | |

Example of the response shape:

```json
{
  "id": 1,
  "topic": "exam_stress",
  "created_at": "2026-12-08T10:00:00+00:00",
  "exercise": {
    "title": "Make a five-minute revision plan",
    "steps": [
      "Pick one topic you want to review.",
      "Set a timer for five minutes and try one practice question.",
      "After the timer, write down one thing you now understand better."
    ]
  }
}
```

See the [README](README.md) to start both apps and reproduce the demo.


## Local launch commands

From the repository root, build React and start FastAPI:

```bash
npm --prefix frontend ci
npm --prefix frontend run build
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
backend/.venv/bin/python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The API playground is at http://127.0.0.1:8000/docs.

## Tech stack

- **React** renders the landing page and check-in form. The browser sends the selected topic with `fetch()`.
- **Vite** builds the React app and proxies API requests during development.
- **FastAPI** validates each topic, saves the check-in and returns the matching exercise as JSON.
- **SQLite** stores check-ins in a local file that FastAPI creates on startup and Git ignores.
