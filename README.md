# FastAPI Practice App

A full-stack practice project pairing a **FastAPI** backend (PostgreSQL + SQLAlchemy) with a **React** frontend.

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
3. Ensure a local PostgreSQL instance is running with a `test` database, then run:
   ```bash
   uvicorn main:app --reload
   ```

> ⚠️ `database.py` and `practice/main.py` currently hardcode a local dev PostgreSQL URL (`postgresql://postgres:12345@localhost:5432/test`). Since it targets `localhost` only, it's low-risk, but for production move it to an environment variable (e.g. via `.env` + `python-dotenv`).

### Frontend
```bash
cd frontend
npm install
npm start
```

## Notes
- `myenv/` and `practice/pratice/` are local virtual environments — git-ignored, not committed. Recreate them with `python -m venv` as needed.
