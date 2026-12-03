import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient


with patch.dict(os.environ, {"DATABASE_URL": "sqlite://"}):
    from main import app, products


class CatalogTests(unittest.TestCase):
    def setUp(self):
        original = products.copy()
        self.addCleanup(products.__setitem__, slice(None), original)
        self.client = TestClient(app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def test_lookup_after_deleting_an_earlier_row(self):
        response = self.client.delete("/product", params={"id": 1})
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/product/2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Monitor")
        self.assertEqual(response.json()["id"], 2)

    def test_lookup_uses_requested_id_not_list_position(self):
        product = {"id": 42, "title": "Adapter", "price": 12.5, "quantity": 4}
        response = self.client.post("/product", json=product)
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/product/42")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), product)
