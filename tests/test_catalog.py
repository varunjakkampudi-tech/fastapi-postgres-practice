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

    async def test_ui_can_create_update_list_and_delete_id_zero(self):
        product = {"id": 0, "title": "Desk Lamp", "price": 10.25, "quantity": 2}
        self.assertEqual((await self.client.post("/product", json=product)).json(), product)
        duplicate = await self.client.post("/product", json=product)
        self.assertEqual(duplicate.status_code, 409)
        updated = {**product, "title": "Reading Lamp", "quantity": 3}
        response = await self.client.put("/product", params={"id": 0}, json=updated)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), updated)
        self.assertIn(updated, (await self.client.get("/products")).json())
        response = await self.client.delete("/product", params={"id": 0})
        self.assertEqual(response.status_code, 200)
        self.assertEqual((await self.client.get("/product/0")).status_code, 404)
        self.assertNotIn(updated, (await self.client.get("/products")).json())

    async def test_missing_mutation_reports_404_instead_of_success(self):
        product = {"id": 90, "title": "Missing", "price": 10, "quantity": 1}
        update = await self.client.put("/product", params={"id": 90}, json=product)
        delete = await self.client.delete("/product", params={"id": 90})
        self.assertEqual(update.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        self.assertEqual(update.json(), {"detail": "Product not found"})

    async def test_update_cannot_replace_another_id(self):
        product = {"id": 2, "title": "Replaced", "price": 10, "quantity": 1}
        result = await self.client.put("/product", params={"id": 1}, json=product)
        self.assertEqual(result.status_code, 400)
        self.assertEqual((await self.client.get("/product/1")).json()["title"], "Laptop")
        self.assertEqual((await self.client.get("/product/2")).json()["title"], "Monitor")

    async def test_standard_local_ui_can_preflight_update(self):
        response = await self.client.options(
            "/product",
            headers={
                "Origin": "http://127.0.0.1:3000",
                "Access-Control-Request-Method": "PUT",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["access-control-allow-origin"],
            "http://127.0.0.1:3000",
        )
        self.assertIn("PUT", response.headers["access-control-allow-methods"])

    async def test_product_integers_match_postgres_column_bounds(self):
        smallest = {"id": -2_147_483_648, "title": "Bounded", "price": 1, "quantity": 0}
        largest = {**smallest, "id": 2_147_483_647, "quantity": 2_147_483_647}
        for product in (smallest, largest):
            with self.subTest(accepted=product):
                response = await self.client.post("/product", json=product)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), product)
        for invalid in (
            {**smallest, "id": -2_147_483_649},
            {**largest, "id": 2_147_483_648},
            {**largest, "quantity": 2_147_483_648},
        ):
            with self.subTest(rejected=invalid):
                created = await self.client.post("/dbproduct", json=invalid)
                in_memory = await self.client.post("/product", json=invalid)
                updated = await self.client.put(
                    "/product", params={"id": largest["id"]}, json=invalid
                )
                field = "id" if invalid["id"] != largest["id"] else "quantity"
                for response in (in_memory, updated, created):
                    self.assertEqual(response.status_code, 422)
                    self.assertEqual(response.json()["detail"][0]["loc"], ["body", field])
        self.assertEqual((await self.client.get(f"/product/{largest['id']}")).json(), largest)
