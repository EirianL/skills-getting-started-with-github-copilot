import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.activity = {
            "description": "Test",
            "schedule": "Friday",
            "max_participants": 4,
            "participants": ["student@example.com", "student@example.com", "other@example.com"],
        }
        self.activities_patch = patch.dict(activities, {"Test Club": self.activity}, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)

    def test_unregister_removes_all_registrations_for_student(self):
        response = self.client.delete(
            "/activities/Test%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.activity["participants"], ["other@example.com"])
        self.assertEqual(self.client.get("/activities").json()["Test Club"]["participants"], ["other@example.com"])

    def test_unknown_activity_or_student_returns_not_found(self):
        for path, email in [
            ("/activities/Unknown/signup", "student@example.com"),
            ("/activities/Test%20Club/signup", "unknown@example.com"),
        ]:
            with self.subTest(path=path, email=email):
                response = self.client.delete(path, params={"email": email})
                self.assertEqual(response.status_code, 404)
        self.assertEqual(len(self.activity["participants"]), 3)


if __name__ == "__main__":
    unittest.main()
