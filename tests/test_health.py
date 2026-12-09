"""Tests for the lightweight GET /health endpoint."""

import asyncio
import unittest
from unittest.mock import MagicMock, patch

from src.routes.health import health_check


class TestHealthEndpoint(unittest.TestCase):
    def test_health_returns_healthy_with_loaded_kb(self):
        fake_store = MagicMock()
        fake_store.is_empty.return_value = False
        fake_store.count = 42

        with patch("src.routes.health.get_vectorstore", return_value=fake_store):
            payload = asyncio.run(health_check())

        self.assertEqual(payload["status"], "healthy")
        self.assertIn("service", payload)
        self.assertEqual(payload["version"], "0.1.0")
        self.assertEqual(payload["knowledge_base"], {"loaded": True, "chunks": 42})

    def test_health_remains_healthy_when_vectorstore_fails(self):
        with patch(
            "src.routes.health.get_vectorstore",
            side_effect=RuntimeError("index missing"),
        ):
            payload = asyncio.run(health_check())

        self.assertEqual(payload["status"], "healthy")
        self.assertEqual(payload["knowledge_base"], {"loaded": False, "chunks": 0})


if __name__ == "__main__":
    unittest.main()
