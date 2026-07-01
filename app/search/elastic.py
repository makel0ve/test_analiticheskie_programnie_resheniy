from elasticsearch import AsyncElasticsearch, NotFoundError

from app.core.config import get_settings

settings = get_settings()
elastic_client = AsyncElasticsearch(settings.elasticsearch_url)


def get_elastic_client() -> AsyncElasticsearch:
    return elastic_client


async def create_index() -> None:
    exists = await elastic_client.indices.exists(index=settings.elastic_index)
    if exists:
        return

    await elastic_client.indices.create(
        index=settings.elastic_index,
        mappings={
            "properties": {
                "id": {"type": "integer"},
                "text": {
                    "type": "text",
                    "analyzer": "russian",
                },
            },
        },
    )


async def index_document(document_id: int, text: str) -> None:
    await elastic_client.index(
        index=settings.elastic_index,
        id=document_id,
        document={
            "id": document_id,
            "text": text,
        },
        refresh=True,
    )


async def search_documents(query: str, limit: int = 20) -> list[int]:
    response = await elastic_client.search(
        index=settings.elastic_index,
        size=limit,
        query={
            "match": {
                "text": query,
            },
        },
    )
    hits = response["hits"]["hits"]

    return [int(hit["_source"]["id"]) for hit in hits]


async def delete_document(document_id: int) -> bool:
    try:
        await elastic_client.delete(
            index=settings.elastic_index,
            id=document_id,
            refresh=True,
        )

    except NotFoundError:
        return False

    return True


async def close_elastic_client() -> None:
    await elastic_client.close()
