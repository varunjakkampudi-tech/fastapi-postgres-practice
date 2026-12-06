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

- **React UI:** In a second terminal, run `cd frontend`, `npm ci`, and `npm start`. The [UI code](frontend/src/App.js) uses an API at `http://localhost:8000`. Its write calls use plural `/products` paths that do not match the current API. Use Swagger for writes until the integration is fixed.
- **User API:** A separate [exercise](practice/main.py) covers query parameters, request logging, and user CRUD. From the repository root, run `.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir practice --port 8001` in a separate terminal. That separate example still has a hardcoded local database configuration. Do not deploy it or reuse its sample credentials; use disposable local credentials and data only.

This repository is for local practice, not production.

## Regression checks

Run `python -m pip install -r requirements-dev.txt` and
`python -m unittest discover -s tests -v` for the in-memory product ID
regressions. Those tests use SQLite at startup. To verify the database
routes too, use the dedicated PostgreSQL instance above and create, read,
update, and delete a synthetic product under `/dbproduct`.

This applies to the root product API only. The separate `practice/` app
does not use this environment setting.
