from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Document


async def create_document(session: AsyncSession, document: Document) -> Document:
    session.add(document)
    await session.commit()
    await session.refresh(document)

    return document


async def upsert_document(session: AsyncSession, document: Document) -> Document:
    stmt = (
        insert(Document)
        .values(
            id=document.id,
            text=document.text,
            created_date=document.created_date,
            rubrics=document.rubrics,
        )
        .on_conflict_do_update(
            index_elements=[Document.id],
            set_={
                "text": document.text,
                "created_date": document.created_date,
                "rubrics": document.rubrics,
            },
        )
        .returning(Document)
    )
    result = await session.execute(stmt)
    await session.commit()

    return result.scalar_one()


async def get_document_by_id(
    session: AsyncSession,
    document_id: int,
) -> Document | None:
    return await session.get(Document, document_id)


async def get_documents_by_ids(
    session: AsyncSession,
    ids: Sequence[int],
    limit: int = 20,
) -> list[Document]:
    if not ids:
        return []

    stmt = (
        select(Document)
        .where(Document.id.in_(ids))
        .order_by(Document.created_date.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)

    return list(result.scalars().all())


async def delete_document_by_id(session: AsyncSession, document_id: int) -> bool:
    stmt = delete(Document).where(Document.id == document_id)
    result = await session.execute(stmt)
    await session.commit()

    return result.rowcount > 0
