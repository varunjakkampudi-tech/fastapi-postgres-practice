import os
import unittest
from unittest.mock import patch

import httpx


with patch.dict(os.environ, {"DATABASE_URL": "sqlite://"}):
    from main import app, products


class CatalogTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        original = products.copy()
        self.addCleanup(products.__setitem__, slice(None), original)
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        self.client = httpx.AsyncClient(transport=transport, base_url="http://test.local")
        self.addAsyncCleanup(self.client.aclose)

    async def test_lookup_after_deleting_an_earlier_row(self):
        response = await self.client.delete("/product", params={"id": 1})
        self.assertEqual(response.status_code, 200)

        response = await self.client.get("/product/2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Monitor")
        self.assertEqual(response.json()["id"], 2)

    async def test_lookup_uses_requested_id_not_list_position(self):
        product = {"id": 42, "title": "Adapter", "price": 12.5, "quantity": 4}
        response = await self.client.post("/product", json=product)
        self.assertEqual(response.status_code, 200)

        response = await self.client.get("/product/42")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), product)
