from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _strip_required_text(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be blank")
    return cleaned


def _strip_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


class BookCreate(BaseModel):
    """Request schema for creating a new book."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Title of the book",
        examples=["Designing Data-Intensive Applications"],
    )
    author: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Author of the book",
        examples=["Martin Kleppmann"],
    )
    isbn: str | None = Field(
        default=None,
        min_length=10,
        max_length=20,
        description="Unique ISBN-10 or ISBN-13 identifier",
        examples=["9781449373320"],
    )
    published_year: int | None = Field(
        default=None,
        ge=1000,
        le=2100,
        description="Publication year",
        examples=[2017],
    )
    pages: int | None = Field(
        default=None,
        gt=0,
        le=50000,
        description="Total page count",
        examples=[616],
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Optional book summary",
        examples=["The big ideas behind reliable, scalable, and maintainable systems."],
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        return _strip_required_text(value, "title")

    @field_validator("author")
    @classmethod
    def validate_author(cls, value: str) -> str:
        return _strip_required_text(value, "author")

    @field_validator("isbn", "description")
    @classmethod
    def normalize_optional_strings(cls, value: str | None) -> str | None:
        return _strip_optional_text(value)


class BookUpdate(BaseModel):
    """Request schema for partially updating an existing book."""

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Updated book title",
        examples=["Clean Architecture"],
    )
    author: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Updated author name",
        examples=["Robert C. Martin"],
    )
    isbn: str | None = Field(
        default=None,
        min_length=10,
        max_length=20,
        description="Updated unique ISBN-10 or ISBN-13 identifier",
        examples=["9780134494166"],
    )
    published_year: int | None = Field(
        default=None,
        ge=1000,
        le=2100,
        description="Updated publication year",
        examples=[2017],
    )
    pages: int | None = Field(
        default=None,
        gt=0,
        le=50000,
        description="Updated page count",
        examples=[432],
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Updated book summary",
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_required_text(value, "title")

    @field_validator("author")
    @classmethod
    def validate_author(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_required_text(value, "author")

    @field_validator("isbn", "description")
    @classmethod
    def normalize_optional_strings(cls, value: str | None) -> str | None:
        return _strip_optional_text(value)

    @model_validator(mode="after")
    def validate_partial_payload(self) -> "BookUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided for update")
        for required_field in ("title", "author"):
            if required_field in self.model_fields_set and getattr(self, required_field) is None:
                raise ValueError(f"{required_field} cannot be null")
        return self


class BookResponse(BaseModel):
    """Response schema representing a persisted book record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    isbn: str | None
    published_year: int | None
    pages: int | None
    description: str | None
    created_at: datetime
    updated_at: datetime


class PaginatedBooksResponse(BaseModel):
    """Paginated list response for books."""

    items: list[BookResponse]
    total: int
    page: int
    size: int
    total_pages: int
