import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("GROQ_API_KEY", "gsk_test_placeholder")
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-anon-key")

from fastapi.testclient import TestClient

import main
from db import get_history


class MockResponse:
    status_code = 200

    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload

    def raise_for_status(self):
        pass


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_pitch_history_requires_authentication(self):
        response = self.client.get("/history")
        self.assertEqual(response.status_code, 401)

    def test_history_query_is_scoped_to_verified_user(self):
        with patch.object(
            main.httpx,
            "get",
            return_value=MockResponse({"id": "user-1"}),
        ):
            user = main.get_current_user("Bearer verified-token")

        with patch("db.httpx.request", return_value=MockResponse([])) as request:
            self.assertEqual(get_history(user.id, user.access_token), [])

        self.assertEqual(request.call_args.kwargs["params"]["user_id"], "eq.user-1")
        self.assertEqual(
            request.call_args.kwargs["headers"]["Authorization"],
            "Bearer verified-token",
        )


if __name__ == "__main__":
    unittest.main()
