"""Run the root API over loopback and verify process vs. file lifetime."""
import contextlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
LISTENING = re.compile(r"Uvicorn running on http://127\.0\.0\.1:(\d+)\b")


@contextlib.contextmanager
def serve_catalog(directory, database_url, run):
    log = directory / f"server-{run}.log"
    env = {key: value for key, value in os.environ.items() if not key.startswith("UVICORN_")}
    env["DATABASE_URL"] = database_url
    with log.open("wb") as output:
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1",
             "--port", "0", "--workers", "1"],
            cwd=ROOT,
            env=env,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 12
            while process.poll() is None and time.monotonic() < deadline:
                ready = LISTENING.search(log.read_text(encoding="utf-8", errors="replace"))
                if ready:
                    yield f"http://127.0.0.1:{ready[1]}"
                    return
                time.sleep(0.05)
            raise RuntimeError(f"Disposable Uvicorn process did not start:\n{log.read_text(errors='replace')}")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


def call(base, path, method="GET", body=None):
    data = None if body is None else json.dumps(body).encode()
    request = Request(base + path, method=method, data=data)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    opener = build_opener(ProxyHandler({}))
    try:
        response = opener.open(request, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


class CatalogRestartTests(unittest.TestCase):
    def test_memory_resets_but_database_record_survives_process_restart(self):
        memory = {"id": 501, "title": "Process only", "price": 25, "quantity": 2}
        database = {"id": 502, "title": "File-backed", "price": 35, "quantity": 3}
        with tempfile.TemporaryDirectory(prefix="catalog-restart-") as temp:
            directory = Path(temp)
            database_url = f"sqlite:///{(directory / 'catalog.sqlite3').as_posix()}"
            with serve_catalog(directory, database_url, run=1) as base:
                self.assertEqual(call(base, "/product", "POST", memory), (200, memory))
                status, catalog = call(base, "/dbproduct", "POST", database)
                self.assertEqual(status, 200)
                self.assertIn(database, catalog)
                self.assertEqual(call(base, "/product/501"), (200, memory))
                self.assertEqual(call(base, "/dbproduct/502"), (200, database))
                self.assertEqual(call(base, "/dbproduct/501")[0], 404)
                self.assertEqual(call(base, "/product/502")[0], 404)

            with serve_catalog(directory, database_url, run=2) as base:
                self.assertEqual(call(base, "/product/501")[0], 404)
                self.assertEqual(call(base, "/dbproduct/502"), (200, database))
