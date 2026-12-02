import math

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.book import Book
from app.schemas.book import (
    BookCreate,
    BookResponse,
    BookUpdate,
    PaginatedBooksResponse,
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new book",
    responses={
        409: {"description": "A book with the given ISBN already exists."},
    },
)
async def create_book(
    payload: BookCreate,
    db: AsyncSession = Depends(get_db),
) -> Book:
    """Create and persist a new book record in PostgreSQL."""
    book = Book(**payload.model_dump())
    db.add(book)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this ISBN already exists.",
        ) from exc

    await db.refresh(book)
    return book


@router.get(
    "",
    response_model=PaginatedBooksResponse,
    summary="List books with pagination",
)
async def list_books(
    page: int = Query(1, ge=1, description="1-based page number"),
    size: int = Query(10, ge=1, le=100, description="Number of records per page"),
    db: AsyncSession = Depends(get_db),
) -> PaginatedBooksResponse:
    """Return a paginated list of books ordered by ascending ID."""
    total = await db.scalar(select(func.count()).select_from(Book)) or 0
    offset = (page - 1) * size
    result = await db.scalars(
        select(Book).order_by(Book.id.asc()).offset(offset).limit(size)
    )
    items = list(result.all())
    total_pages = math.ceil(total / size) if total > 0 else 0

    return PaginatedBooksResponse(
        items=[BookResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        size=size,
        total_pages=total_pages,
    )


@router.patch(
    "/{id}",
    response_model=BookResponse,
    summary="Partially update a book",
    responses={
        404: {"description": "Book not found."},
        409: {"description": "A book with the given ISBN already exists."},
    },
)
async def update_book(
    payload: BookUpdate,
    id: int = Path(..., ge=1, description="ID of the book to update"),
    db: AsyncSession = Depends(get_db),
) -> Book:
    """Partially update an existing book record by ID."""
    book = await db.get(Book, id)
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {id} not found.",
        )

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this ISBN already exists.",
        ) from exc

    await db.refresh(book)
    return book
