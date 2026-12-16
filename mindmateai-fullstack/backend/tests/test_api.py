from datetime import datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


class CheckInAPITests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.db_path = Path(directory) / "data" / "app.db"
        self.assertFalse(self.db_path.exists())
        self.enterContext(patch.object(main, "DB_PATH", self.db_path))

    def test_startup_creates_sqlite_and_check_in_survives_restart(self):
        with TestClient(main.app) as client:
            self.assertTrue(self.db_path.is_file())
            request = client.post("/check-ins", json={"topic": "exam_stress"})
            self.assertEqual(request.status_code, 201)
            result = request.json()
            self.assertEqual(result["topic"], "exam_stress")
            self.assertEqual(result["exercise"]["title"], "Make a five-minute revision plan")
            self.assertTrue(result["exercise"]["steps"])
            self.assertIsNotNone(datetime.fromisoformat(result["created_at"]).tzinfo)
            self.assertEqual(request.headers["location"], f"/check-ins/{result['id']}")
            self.assertEqual(client.get(request.headers["location"]).json(), result)
        with TestClient(main.app) as client:
            self.assertEqual(client.get(f"/check-ins/{result['id']}").json(), result)
        with sqlite3.connect(self.db_path) as connection:
            rows = connection.execute("SELECT id, topic, created_at FROM check_ins").fetchall()
            self.assertEqual(rows, [(result["id"], "exam_stress", result["created_at"])])

    def test_combined_frontend_api_prefix(self):
        with TestClient(main.app) as client:
            response = client.post("/api/check-ins", json={"topic": "exam_stress"})
            self.assertEqual(response.status_code, 201)
            result = response.json()
            self.assertEqual(client.get(f"/api/check-ins/{result['id']}").json(), result)

    def test_suggests_an_exercise_for_each_topic(self):
        with TestClient(main.app) as client:
            titles = set()
            for topic in main.EXERCISES:
                response = client.post("/check-ins", json={"topic": topic})
                self.assertEqual(response.status_code, 201)
                titles.add(response.json()["exercise"]["title"])
            self.assertEqual(len(titles), 3)

    def test_rejects_unknown_topics_or_personal_fields_and_handles_missing_id(self):
        with TestClient(main.app) as client:
            self.assertEqual(client.post("/check-ins", json={"topic": "unknown"}).status_code, 422)
            self.assertEqual(
                client.post("/check-ins", json={"topic": "exam_stress", "name": "Demo"}).status_code,
                422,
            )
            self.assertEqual(client.get("/check-ins/12345").status_code, 404)
            self.assertEqual(client.get("/health").json(), {"status": "ok"})
            self.assertEqual(client.get("/docs").status_code, 200)


if __name__ == "__main__":
    unittest.main()
