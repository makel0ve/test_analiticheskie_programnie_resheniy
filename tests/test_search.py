from datetime import datetime
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from app.db.session import get_session
from app.main import app


async def override_session():
    yield object()


@pytest.mark.asyncio
async def test_search_returns_documents(monkeypatch):
    async def fake_search_documents(session, query):
        assert query == "конкурс"
        return [
            SimpleNamespace(
                id=2,
                text="Второй конкурс",
                created_date=datetime(2019, 6, 1, 12, 0, 0),
                rubrics=["VK-2"],
            ),
            SimpleNamespace(
                id=1,
                text="Первый конкурс",
                created_date=datetime(2019, 5, 1, 12, 0, 0),
                rubrics=["VK-1"],
            ),
        ]

    monkeypatch.setattr(
        "app.api.routers.documents_service.search_documents",
        fake_search_documents,
    )
    app.dependency_overrides[get_session] = override_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/search", params={"q": "конкурс"})

    app.dependency_overrides.clear()

    assert response.status_code == 200
    data = response.json()
    assert data == [
        {
            "id": 2,
            "text": "Второй конкурс",
            "created_date": "2019-06-01T12:00:00",
            "rubrics": ["VK-2"],
        },
        {
            "id": 1,
            "text": "Первый конкурс",
            "created_date": "2019-05-01T12:00:00",
            "rubrics": ["VK-1"],
        },
    ]


@pytest.mark.asyncio
async def test_search_requires_non_empty_query():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/search", params={"q": ""})

    assert response.status_code == 422
