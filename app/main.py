from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import engine
from app.routers.books import router as books_router

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Manage startup and shutdown lifecycle for database resources."""
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "FastAPI CRUD application for managing books in PostgreSQL using "
        "SQLAlchemy (asyncio), asyncpg, Pydantic v2, and Alembic migrations."
    ),
    lifespan=lifespan,
)

app.include_router(books_router)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
async def health_check() -> dict[str, str]:
    """Verify API and PostgreSQL database connectivity."""
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok"}
