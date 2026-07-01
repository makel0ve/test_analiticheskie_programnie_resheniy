from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import router
from app.core.config import get_settings
from app.db.session import init_db
from app.search.elastic import close_elastic_client, create_index

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    await create_index()
    yield
    await close_elastic_client()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Simple full-text search service for documents.",
    lifespan=lifespan,
)
app.include_router(router)
