from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repository
from app.db.models import Document
from app.search import elastic

SEARCH_CANDIDATE_LIMIT = 1000
SEARCH_RESULT_LIMIT = 20


async def search_documents(session: AsyncSession, query: str) -> list[Document]:
    clean_query = query.strip()
    if not clean_query:
        return []

    document_ids = await elastic.search_documents(
        clean_query,
        limit=SEARCH_CANDIDATE_LIMIT,
    )
    return await repository.get_documents_by_ids(
        session,
        document_ids,
        limit=SEARCH_RESULT_LIMIT,
    )


async def delete_document(session: AsyncSession, document_id: int) -> bool:
    deleted_from_db = await repository.delete_document_by_id(session, document_id)
    if not deleted_from_db:
        return False

    await elastic.delete_document(document_id)
    return True
