# FastAPI + PostgreSQL Practice Lab

Two FastAPI exercises and a separate React product UI. Use this repository to compare in-memory and SQLAlchemy-backed persistence, then study a smaller user API with request middleware.

## Start the product API

1. Start a disposable local PostgreSQL instance and create a database named `test`. The API creates its tables at startup, but it does not create the database. Set `DATABASE_URL` in the shell running Uvicorn. Replace the example values with those for the local instance, and do not commit credentials.

   ```powershell
   $env:DATABASE_URL = 'postgresql://USER:PASSWORD@127.0.0.1:5432/test'
   ```

   On Bash, use `export DATABASE_URL='postgresql://USER:PASSWORD@127.0.0.1:5432/test'`.
2. From the repository root, create a virtual environment, install the pinned requirements, and start the product app. These commands work in PowerShell without activating the environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

On macOS or Linux, use `./.venv/bin/python` in place of the Windows executable path. Open [Swagger UI](http://localhost:8000/docs) to try the endpoints.

| Exercise | List | Create | Read one | Update / delete |
| --- | --- | --- | --- | --- |
| In-memory products | `GET /products` | `POST /product` | `GET /product/{id}` | `PUT /product?id=…` and `DELETE /product?id=…` |
| PostgreSQL products | `GET /dbproducts` | `POST /dbproduct` | `GET /dbproduct/{id}` | `PUT /dbproduct?id=…` and `DELETE /dbproduct?id=…` |

## How a request is handled

```mermaid
flowchart LR
    Browser["React catalog UI"] --> Client["products-api.mjs"]
    Client --> MemoryRoutes["/products and /product"]
    Swagger["Swagger UI or HTTP client"] --> MemoryRoutes
    Swagger --> DBRoutes["/dbproducts and /dbproduct"]
    MemoryRoutes --> Memory["Process-local product list protected by a lock"]
    DBRoutes --> Session["getDB: one SQLAlchemy session per request"]
    Session --> DB[("Disposable PostgreSQL catalog")]
    Startup["Import main.py"] --> Init["Create and seed only if the product table is absent"]
    Init --> DB
```

- [`main.py`](main.py) defines both route families. They share the [validated request shape](models.py), but **writes do not synchronize** between the process-local list and the [database table](database_models.py).
- [`database.py`](database.py) reads `DATABASE_URL` and configures the engine. Even if you only use the in-memory routes, importing the app still connects to the configured database to initialize its tables. That convenience is not a migration strategy.
- Both product APIs trim outer whitespace from titles and reject blank titles, negative prices, and negative quantities as field-level `422` errors before writing. Price and quantity can be zero. Product IDs must fit PostgreSQL’s signed 32-bit `INTEGER` range (−2,147,483,648 to 2,147,483,647); quantities cannot exceed 2,147,483,647. Both product APIs reject out-of-range body values with `422`. This is a request-model rule, not a database constraint or a cleanup of previously saved rows.
- A PostgreSQL create adds a row and attempts to commit. A duplicate primary key rolls back the session and returns `409`; a successful create returns the current database catalog, whereas the in-memory create returns just the new record.
- The database list has no explicit sort; do not depend on row order. In-memory edits reset when the API process restarts; Database edits persist as long as the local database is retained, including when all products were deleted. Starter products are inserted only when the product table is first created. Run this practice bootstrap with one process on first launch; it is not a concurrent migration runner.

### Compare the two stores

With the product API running against a **fresh disposable** PostgreSQL catalog, run these commands in a Bash shell. Use `curl.exe` if running the equivalent calls in Windows PowerShell.

```bash
curl --fail-with-body -sS -X POST http://127.0.0.1:8000/product \
  -H 'Content-Type: application/json' \
  -d '{"id":101,"title":"Practice mouse","price":25,"quantity":2}'
curl -sS -i http://127.0.0.1:8000/product/101     # 200: present in memory
curl -sS -i http://127.0.0.1:8000/dbproduct/101   # 404: not written to PostgreSQL
curl --fail-with-body -sS -X DELETE 'http://127.0.0.1:8000/product?id=101'
```

To practice the persistent path, repeat the same operation with `/dbproduct` and a different unused ID, then restart Uvicorn with the same `DATABASE_URL` and read it again. Delete the practice row when finished.

## Optional exercises

- **React UI:** In a second terminal, run `cd frontend`, `npm ci`, and `npm start`. Open `http://127.0.0.1:3000`; the development server listens only on loopback and the UI calls the product API on `127.0.0.1:8000`. The API allows only the local frontend origins `127.0.0.1:3000` and `localhost:3000` for cross-origin calls. The form reads, creates, updates, and deletes records in the **in-memory** exercise, not the PostgreSQL table. If serving a production frontend build yourself, serve it and the API through the same origin. Run `npm run test:api` from `frontend` for the request contract checks.
- **User API:** A separate [exercise](practice/main.py) covers query parameters, request logging, and user CRUD. From the repository root, run `.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir practice --port 8001` in a separate terminal. That separate example still has a hardcoded local database configuration. Do not deploy it or reuse its sample credentials; use disposable local credentials and data only.

This repository is for local practice, not production.

## Regression checks

Run `python -m pip install -r requirements-dev.txt` and
`python -m unittest discover -s tests -v` for the in-memory product ID and CRUD
regressions (including missing and duplicate IDs). Those tests use SQLite at startup.

To verify persistence across an API process restart without setting up PostgreSQL,
run this local smoke test from the repository root after installing the dev requirements:

```bash
python -m unittest discover -s tests -p test_catalog_restart.py -v
```

The smoke test runs two successive Uvicorn processes on automatically assigned
loopback ports, using a fresh temporary SQLite file instead of any configured
database. It proves that the memory-only row disappears after restart while
the SQL-backed row remains. This does not verify PostgreSQL-specific SQL or
duplicate-key handling; use the PostgreSQL contract job for that evidence.

The separate PostgreSQL CI job starts a disposable PostgreSQL 17 instance and
checks persistent CRUD and the database error contract: missing IDs return
`404`, duplicate creates return `409`, and an update with conflicting IDs
returns `400`. To run the same tests locally, create a **disposable** loopback
instance on a non-default port with database `catalog_ci` and role
`catalog_test`. Point `CATALOG_TEST_POSTGRES_URL` at that instance. Generate
a random 32-character lowercase hexadecimal test marker, set
`CATALOG_TEST_POSTGRES_MARKER` to it, and run
`COMMENT ON DATABASE catalog_ci IS 'fastapi-catalog-ci:<marker>';` as the
owner of the disposable database, replacing `<marker>` with that value.
The suite checks the database comment before importing the application.
Then run:

```bash
python -m unittest discover -s tests -p test_db_catalog.py -v
```

Run this suite in a separate process from the in-memory tests. Do not use a
shared, existing or production database; the suite writes synthetic rows.

This applies to the root product API only. The separate `practice/` app
does not use this environment setting.
