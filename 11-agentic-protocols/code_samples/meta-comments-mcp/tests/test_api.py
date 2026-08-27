from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

from starlette.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

os.environ["META_DEMO_MODE"] = "true"

import api  # noqa: E402


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["META_DEMO_MODE"] = "true"
        self.client = TestClient(api.app)

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])

    def test_accounts_in_demo_mode(self) -> None:
        response = self.client.get("/api/accounts")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["demo_mode"])
        self.assertEqual(payload["instagram"]["username"], "contosoproducts")

    def test_search_json_and_csv(self) -> None:
        json_response = self.client.get(
            "/api/comments/search",
            params={"keywords": "headphones,charger"},
        )
        self.assertEqual(json_response.status_code, 200)
        payload = json_response.json()
        self.assertGreaterEqual(payload["match_count"], 4)

        csv_response = self.client.get(
            "/api/comments/search",
            params={"keywords": "warranty", "format": "csv"},
        )
        self.assertEqual(csv_response.status_code, 200)
        self.assertIn("text/csv", csv_response.headers["content-type"])
        self.assertIn("warranty", csv_response.text.lower())

    def test_ui_is_served(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Product comments from Facebook and Instagram", response.text)

    def test_facebook_posts_endpoint(self) -> None:
        response = self.client.get("/api/facebook/posts")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.json()["count"], 1)


if __name__ == "__main__":
    unittest.main()
