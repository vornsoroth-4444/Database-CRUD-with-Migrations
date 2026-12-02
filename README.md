# Books CRUD API (FastAPI + PostgreSQL + Alembic)

RESTful API for managing books in PostgreSQL using **FastAPI**, **SQLAlchemy (asyncio)**, **asyncpg**, **Pydantic v2**, and **Alembic** migrations.

## Endpoints

- `POST /books` — Create a new book record in PostgreSQL (`201 Created`).
- `GET /books?page=1&size=10` — List books with pagination (`200 OK`).
- `PATCH /books/{id}` — Partially update an existing book record (`200 OK`).
- `GET /health` — Check API and PostgreSQL connectivity (`200 OK`).

Interactive Swagger UI documentation is available at `/docs`.

## Setup & Run

1. **Start PostgreSQL (Docker):**
   ```powershell
   docker compose up -d --wait
   ```

2. **Install dependencies:**
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. **Apply Alembic database migrations:**
   ```powershell
   .\.venv\Scripts\alembic.exe upgrade head
   ```

4. **Start the FastAPI server:**
   ```powershell
   .\.venv\Scripts\uvicorn.exe app.main:app --reload
   ```
   Open http://127.0.0.1:8000/docs in your browser.

## Run Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
