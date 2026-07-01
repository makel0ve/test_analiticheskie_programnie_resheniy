import pytest
from httpx import ASGITransport, AsyncClient

from app.db.session import get_session
from app.main import app


async def override_session():
    yield object()


@pytest.mark.asyncio
async def test_delete_document_returns_success(monkeypatch):
    async def fake_delete_document(session, document_id):
        assert document_id == 1
        return True

    monkeypatch.setattr(
        "app.api.routers.documents_service.delete_document",
        fake_delete_document,
    )
    app.dependency_overrides[get_session] = override_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete("/documents/1")

    app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"id": 1, "deleted": True}


@pytest.mark.asyncio
async def test_delete_document_returns_404(monkeypatch):
    async def fake_delete_document(session, document_id):
        return False

    monkeypatch.setattr(
        "app.api.routers.documents_service.delete_document",
        fake_delete_document,
    )
    app.dependency_overrides[get_session] = override_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.delete("/documents/999999")

    app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json() == {"detail": "Document not found"}
