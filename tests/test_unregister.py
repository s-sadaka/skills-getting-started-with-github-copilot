import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.participants = activities["Chess Club"]["participants"]
        self.original_participants = self.participants.copy()

    def tearDown(self):
        self.participants[:] = self.original_participants

    def test_unregister_removes_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup",
            params={"email": "michael@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        participants = self.client.get("/activities").json()["Chess Club"]["participants"]
        self.assertNotIn("michael@mergington.edu", participants)
        self.assertIn("daniel@mergington.edu", participants)

        signup = self.client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "michael@mergington.edu"},
        )
        self.assertEqual(signup.status_code, 200)

    def test_unknown_activity_is_not_found(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "michael@mergington.edu"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unknown_participant_is_not_found(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@mergington.edu"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student not signed up for this activity")
        self.assertEqual(self.participants, self.original_participants)


if __name__ == "__main__":
    unittest.main()
