from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.documents import DeleteResponse, DocumentResponse, HealthResponse
from app.services import documents as documents_service

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/search", response_model=list[DocumentResponse])
async def search_documents(
    q: Annotated[str, Query(min_length=1, description="Text search query")],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[DocumentResponse]:
    documents = await documents_service.search_documents(session, q)
    return [DocumentResponse.model_validate(document) for document in documents]


@router.delete(
    "/documents/{document_id}",
    response_model=DeleteResponse,
    responses={404: {"description": "Document not found"}},
)
async def delete_document(
    document_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> DeleteResponse:
    deleted = await documents_service.delete_document(session, document_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return DeleteResponse(id=document_id, deleted=True)
