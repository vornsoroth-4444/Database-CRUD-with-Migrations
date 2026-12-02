import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_book_success(client: AsyncClient) -> None:
    payload = {
        "title": "  Clean Code  ",
        "author": "Robert C. Martin",
        "isbn": "9780132350884",
        "published_year": 2008,
        "pages": 464,
        "description": "A Handbook of Agile Software Craftsmanship",
    }
    response = await client.post("/books", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] >= 1
    assert data["title"] == "Clean Code"
    assert data["author"] == "Robert C. Martin"
    assert data["isbn"] == "9780132350884"
    assert data["published_year"] == 2008
    assert data["pages"] == 464
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_book_duplicate_isbn_returns_409(client: AsyncClient) -> None:
    payload = {
        "title": "Book One",
        "author": "Author One",
        "isbn": "9780132350884",
    }
    first = await client.post("/books", json=payload)
    assert first.status_code == 201

    duplicate = await client.post(
        "/books",
        json={"title": "Book Two", "author": "Author Two", "isbn": "9780132350884"},
    )
    assert duplicate.status_code == 409
    assert "ISBN" in duplicate.json()["detail"]


@pytest.mark.asyncio
async def test_create_book_validation_error(client: AsyncClient) -> None:
    response = await client.post(
        "/books",
        json={"title": "   ", "author": "Author", "pages": -5},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_books_pagination(client: AsyncClient) -> None:
    for idx in range(1, 6):
        res = await client.post(
            "/books",
            json={"title": f"Book {idx}", "author": f"Author {idx}"},
        )
        assert res.status_code == 201

    page1 = await client.get("/books?page=1&size=2")
    assert page1.status_code == 200
    body1 = page1.json()
    assert len(body1["items"]) == 2
    assert body1["page"] == 1
    assert body1["size"] == 2
    assert body1["total"] >= 5
    assert body1["total_pages"] >= 3

    page2 = await client.get("/books?page=2&size=2")
    assert page2.status_code == 200
    body2 = page2.json()
    assert len(body2["items"]) == 2
    assert body2["items"][0]["id"] != body1["items"][0]["id"]


@pytest.mark.asyncio
async def test_patch_book_partial_update(client: AsyncClient) -> None:
    created = await client.post(
        "/books",
        json={
            "title": "Original Title",
            "author": "Original Author",
            "pages": 200,
        },
    )
    assert created.status_code == 201
    book_id = created.json()["id"]

    patched = await client.patch(
        f"/books/{book_id}",
        json={"title": "Updated Title", "pages": 250},
    )
    assert patched.status_code == 200
    data = patched.json()
    assert data["id"] == book_id
    assert data["title"] == "Updated Title"
    assert data["author"] == "Original Author"
    assert data["pages"] == 250


@pytest.mark.asyncio
async def test_patch_book_not_found(client: AsyncClient) -> None:
    response = await client.patch("/books/999999", json={"title": "Ghost Book"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_patch_book_empty_or_null_required_rejected(client: AsyncClient) -> None:
    created = await client.post(
        "/books",
        json={"title": "Valid Title", "author": "Valid Author"},
    )
    book_id = created.json()["id"]

    empty_resp = await client.patch(f"/books/{book_id}", json={})
    assert empty_resp.status_code == 422

    null_title_resp = await client.patch(f"/books/{book_id}", json={"title": None})
    assert null_title_resp.status_code == 422
