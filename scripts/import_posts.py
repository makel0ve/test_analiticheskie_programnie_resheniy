import asyncio
import ast
import csv
import sys
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.core.config import get_settings  # noqa: E402
from app.db.models import Document  # noqa: E402
from app.db.repository import upsert_document  # noqa: E402
from app.db.session import async_session, init_db  # noqa: E402
from app.search.elastic import close_elastic_client, create_index, index_document  # noqa: E402

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_rubrics(value: str) -> list[str]:
    parsed = ast.literal_eval(value)
    if not isinstance(parsed, list):
        raise ValueError("rubrics must be a list")
    return [str(item) for item in parsed]


async def import_posts() -> int:
    settings = get_settings()
    csv_path = Path(settings.csv_path)
    if not csv_path.is_absolute():
        csv_path = ROOT_DIR / csv_path

    await init_db()
    await create_index()

    imported_count = 0
    async with async_session() as session:
        with csv_path.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for document_id, row in enumerate(reader, start=1):
                document = Document(
                    id=document_id,
                    text=row["text"],
                    created_date=datetime.strptime(row["created_date"], DATE_FORMAT),
                    rubrics=parse_rubrics(row["rubrics"]),
                )
                await upsert_document(session, document)
                await index_document(document.id, document.text)
                imported_count += 1

    await close_elastic_client()
    return imported_count


async def main() -> None:
    imported_count = await import_posts()
    print(f"Imported {imported_count} documents")


if __name__ == "__main__":
    asyncio.run(main())
