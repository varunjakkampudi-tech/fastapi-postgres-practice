import os
import re
import unittest
from unittest.mock import patch

import httpx
from sqlalchemy import text
from sqlalchemy.engine import make_url


@unittest.skipUnless(
    os.getenv("CATALOG_TEST_POSTGRES_URL"),
    "Requires the dedicated loopback catalog_ci PostgreSQL test database.",
)
class PostgreSQLCatalogTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        url = os.environ["CATALOG_TEST_POSTGRES_URL"]
        parsed = make_url(url)
        marker = os.getenv("CATALOG_TEST_POSTGRES_MARKER", "")
        if (
            parsed.get_backend_name() != "postgresql"
            or parsed.host not in {"localhost", "127.0.0.1", "::1"}
            or parsed.database != "catalog_ci"
            or parsed.username != "catalog_test"
            or parsed.port in {None, 5432}
            or parsed.query
            or not re.fullmatch(r"[0-9a-f]{32}", marker)
        ):
            raise RuntimeError("Refusing to test against a non-dedicated PostgreSQL database.")
        with patch.dict(os.environ, {"DATABASE_URL": url}):
            from database import engine

            if engine.url != parsed:
                raise RuntimeError("PostgreSQL tests must be run separately from other tests.")
            cls.addClassCleanup(engine.dispose)
            with engine.connect() as connection:
                database_marker = connection.execute(text(
                    "SELECT pg_catalog.shobj_description(oid, 'pg_database') "
                    "FROM pg_catalog.pg_database WHERE datname = current_database()"
                )).scalar_one()
            if database_marker != f"fastapi-catalog-ci:{marker}":
                raise RuntimeError("The database lacks the matching disposable-test marker.")
            from main import app
        cls.app = app

    async def asyncSetUp(self):
        transport = httpx.ASGITransport(app=self.app, raise_app_exceptions=False)
        self.client = httpx.AsyncClient(transport=transport, base_url="http://test.local")
        self.addAsyncCleanup(self.client.aclose)

    async def test_database_crud_persists_across_requests(self):
        product = {"id": 8101, "title": "Desk Lamp", "price": 10.25, "quantity": 2}
        self.addAsyncCleanup(self.client.delete, "/dbproduct", params={"id": product["id"]})
        created = await self.client.post("/dbproduct", json=product)
        self.assertEqual(created.status_code, 200)
        self.assertIn(product, created.json())
        self.assertEqual((await self.client.get("/dbproduct/8101")).json(), product)
        updated = {**product, "title": "Reading Lamp", "quantity": 4}
        self.assertEqual(
            (await self.client.put("/dbproduct", params={"id": 8101}, json=updated)).status_code,
            200,
        )
        self.assertEqual((await self.client.get("/dbproduct/8101")).json(), updated)
        self.assertEqual((await self.client.delete("/dbproduct", params={"id": 8101})).status_code, 200)
        self.assertEqual((await self.client.get("/dbproduct/8101")).status_code, 404)

    async def test_duplicate_id_is_409_without_overwriting_original(self):
        product = {"id": 8102, "title": "Original", "price": 18.75, "quantity": 1}
        self.addAsyncCleanup(self.client.delete, "/dbproduct", params={"id": product["id"]})
        self.assertEqual((await self.client.post("/dbproduct", json=product)).status_code, 200)
        response = await self.client.post("/dbproduct", json={**product, "title": "Duplicate"})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"detail": "Product ID already exists"})
        self.assertEqual((await self.client.get("/dbproduct/8102")).json(), product)

    async def test_missing_and_mismatched_mutations_have_real_error_statuses(self):
        product = {"id": 8103, "title": "Missing", "price": 1, "quantity": 1}
        requests = (
            await self.client.get("/dbproduct/8103"),
            await self.client.put("/dbproduct", params={"id": 8103}, json=product),
            await self.client.delete("/dbproduct", params={"id": 8103}),
        )
        for response in requests:
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json(), {"detail": "Product not found"})
        original = {**product, "id": 8104, "title": "Original update target"}
        self.addAsyncCleanup(self.client.delete, "/dbproduct", params={"id": original["id"]})
        self.assertEqual((await self.client.post("/dbproduct", json=original)).status_code, 200)
        mismatch = await self.client.put("/dbproduct", params={"id": original["id"]}, json=product)
        self.assertEqual(mismatch.status_code, 400)
        self.assertEqual(mismatch.json(), {"detail": "Product ID cannot change"})
        self.assertEqual((await self.client.get("/dbproduct/8104")).json(), original)
        self.assertEqual((await self.client.get("/dbproduct/8103")).status_code, 404)
