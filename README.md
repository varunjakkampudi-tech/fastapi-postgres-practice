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

```mermaid
flowchart LR
    Client["Swagger UI or HTTP client"] --> App["Product API"]
    App --> RAM["In-memory collection"]
    App --> ORM["SQLAlchemy product model"]
    ORM --> DB["Local PostgreSQL"]
```

Start with the [product routes](main.py), then compare the [request schema](models.py) and [ORM model](database_models.py). The in-memory routes still require PostgreSQL at app startup because the app initializes tables on import.

## Optional exercises

- **React UI:** In a second terminal, run `cd frontend`, `npm ci`, and `npm start`. Open `http://127.0.0.1:3000`; the development server listens only on loopback and the UI calls the product API on `127.0.0.1:8000`. The API allows only the local frontend origins `127.0.0.1:3000` and `localhost:3000` for cross-origin calls. The form reads, creates, updates, and deletes records in the **in-memory** exercise, not the PostgreSQL table. If serving a production frontend build yourself, serve it and the API through the same origin. Run `npm run test:api` from `frontend` for the request contract checks.
- **User API:** A separate [exercise](practice/main.py) covers query parameters, request logging, and user CRUD. From the repository root, run `.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir practice --port 8001` in a separate terminal. That separate example still has a hardcoded local database configuration. Do not deploy it or reuse its sample credentials; use disposable local credentials and data only.

This repository is for local practice, not production.

## Regression checks

Run `python -m pip install -r requirements-dev.txt` and
`python -m unittest discover -s tests -v` for the in-memory product ID and CRUD
regressions (including missing and duplicate IDs). Those tests use SQLite at startup.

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
