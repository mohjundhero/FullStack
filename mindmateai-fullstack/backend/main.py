"""Small, anonymous check-in API for the MindMateAI classroom demo."""
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Literal

from fastapi import APIRouter, FastAPI, HTTPException, Response, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "backend" / "data" / "app.db"
FRONTEND_DIST = ROOT / "frontend" / "dist"
api = APIRouter()

Topic = Literal["exam_stress", "homework_overload", "getting_started"]


class CheckInCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    topic: Topic


class Exercise(BaseModel):
    title: str
    steps: list[str]


class CheckIn(BaseModel):
    id: int
    topic: Topic
    created_at: str
    exercise: Exercise


EXERCISES: dict[Topic, Exercise] = {
    "exam_stress": Exercise(
        title="Make a five-minute revision plan",
        steps=[
            "Pick one topic you want to review.",
            "Set a timer for five minutes and try one practice question.",
            "After the timer, write down one thing you now understand better.",
        ],
    ),
    "homework_overload": Exercise(
        title="Choose one next step",
        steps=[
            "Write your tasks down privately on paper.",
            "Circle the next task that is due.",
            "Pick a piece of it you can finish in ten minutes.",
        ],
    ),
    "getting_started": Exercise(
        title="Try a two-minute start",
        steps=[
            "Open the book, document, or assignment you need.",
            "Spend two minutes reading the instructions or writing a first line.",
            "When the two minutes are up, decide whether to continue or take a short break.",
        ],
    ),
}


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    return conn


@asynccontextmanager
async def lifespan(_: FastAPI):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS check_ins (
                id INTEGER PRIMARY KEY,
                topic TEXT NOT NULL CHECK (
                    topic IN ('exam_stress', 'homework_overload', 'getting_started')
                ),
                created_at TEXT NOT NULL
            )
            """
        )
    yield


app = FastAPI(
    title="MindMateAI Check-in API",
    description="An anonymous classroom demo that stores a selected topic and returns a short study exercise.",
    version="1.0.0",
    lifespan=lifespan,
)


def as_check_in(row: sqlite3.Row) -> CheckIn:
    return CheckIn(
        id=row["id"],
        topic=row["topic"],
        created_at=row["created_at"],
        exercise=EXERCISES[row["topic"]],
    )


@api.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@api.post(
    "/check-ins",
    response_model=CheckIn,
    status_code=status.HTTP_201_CREATED,
)
def create_check_in(payload: CheckInCreate, response: Response) -> CheckIn:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(connect()) as conn, conn:
        check_in_id = conn.execute(
            "INSERT INTO check_ins (topic, created_at) VALUES (?, ?)",
            (payload.topic, created_at),
        ).lastrowid
        row = conn.execute(
            "SELECT id, topic, created_at FROM check_ins WHERE id = ?",
            (check_in_id,),
        ).fetchone()
    response.headers["Location"] = f"/check-ins/{check_in_id}"
    return as_check_in(row)


@api.get(
    "/check-ins/{id}",
    response_model=CheckIn,
    responses={404: {"description": "Check-in not found"}},
)
def read_check_in(id: int) -> CheckIn:
    with closing(connect()) as conn:
        row = conn.execute(
            "SELECT id, topic, created_at FROM check_ins WHERE id = ?", (id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Check-in not found")
    return as_check_in(row)


# Keep the classroom API paths and expose same-origin /api routes for the
# built React app. Register these before the static root mount.
app.include_router(api)
app.include_router(api, prefix="/api", include_in_schema=False)
if (FRONTEND_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
