# FastAPI Practice App

A full-stack practice project pairing a **FastAPI** backend (PostgreSQL + SQLAlchemy) with a separate **React** frontend. The API runs independently. The frontend currently targets a different CRUD route and field layout; use the API docs for reliable backend verification.

## Tech Stack
- FastAPI, Pydantic, SQLAlchemy, psycopg2 (PostgreSQL driver)
- React (Create React App) frontend
- Uvicorn ASGI server

## Project Structure
```
main.py                # FastAPI app entry point (in-memory + DB-backed products API)
models.py               # Pydantic schemas
database.py              # SQLAlchemy engine/session setup
database_models.py        # SQLAlchemy ORM models
frontend/                  # React client (Create React App)
practice/                   # Secondary practice API (users CRUD, middleware, logging)
  ├── main.py
  ├── database/userModel.py
  └── models/userCreate.py
```

## Backend request flow

```mermaid
flowchart LR
    Client[HTTP client or Swagger UI] --> API[FastAPI router]
    API --> Memory[In-memory product list]
    API --> Session[SQLAlchemy session]
    Session --> DB[(PostgreSQL)]
```

`/products` and `/product` demonstrate in-memory CRUD; changes reset with the server process. `/dbproducts` and `/dbproduct` use the database and a per-request session. Startup creates the demo product table and seeds it when empty, so use a dedicated practice database, never a production database.

## Getting Started

### Backend
1. Create and activate a virtual environment:
   ```bash
   python -m venv myenv
   myenv\Scripts\activate      # Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start PostgreSQL with a dedicated `test` database, and set `DATABASE_URL` in the shell that runs Uvicorn. Replace all placeholders with your own local values and do not commit the URL.

   ```bash
   export DATABASE_URL='postgresql://USER:PASSWORD@localhost:5432/test'
   ```

   In PowerShell, use `$env:DATABASE_URL = 'postgresql://USER:PASSWORD@localhost:5432/test'` instead. Then run:
   ```bash
   uvicorn main:app --reload
   ```

> ⚠️ `database.py` and `practice/main.py` currently hardcode a local dev PostgreSQL URL (`postgresql://postgres:12345@localhost:5432/test`). Since it targets `localhost` only, it's low-risk, but for production move it to an environment variable (e.g. via `.env` + `python-dotenv`).

Open [Swagger UI](http://localhost:8000/docs), or run `curl http://localhost:8000/products`.

### Frontend (separate practice UI)
```bash
cd frontend
npm install
npm start
```

## Verification

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

The HTTP regression tests cover sparse and shifted product IDs. They configure SQLite in memory for app startup and do not validate PostgreSQL-specific behavior or the separate React frontend.

## Notes
- `myenv/` and `practice/pratice/` are local virtual environments — git-ignored, not committed. Recreate them with `python -m venv` as needed.
