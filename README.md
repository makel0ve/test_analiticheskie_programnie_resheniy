# Document Search API

Простой асинхронный поисковый сервис по документам из `posts.csv`.

Сервис хранит полные документы в PostgreSQL, а в Elasticsearch держит поисковый индекс с полями `id` и `text`.

## Стек

- FastAPI
- PostgreSQL
- Elasticsearch
- SQLAlchemy Async
- Docker Compose
- Pytest

## Запуск

1. Скопируйте переменные окружения, если файла `.env` еще нет:

```bash
cp .env.example .env
```

2. Поднимите сервисы:

```bash
docker compose up -d --build
```

3. Импортируйте документы из CSV:

```bash
docker compose exec api python scripts/import_posts.py
```

Ожидаемый результат:

```text
Imported 1500 documents
```

4. Проверьте API:

```bash
curl "http://localhost:8000/health"
curl "http://localhost:8000/search?q=конкурс"
curl -X DELETE "http://localhost:8000/documents/1"
```

Swagger UI:

```text
http://localhost:8000/docs
```

OpenAPI JSON:

```text
http://localhost:8000/openapi.json
```

## Генерация docs.json

```bash
docker compose exec api python scripts/export_openapi.py
```

Файл будет сохранен в корень проекта как `docs.json`.

## Тесты

```bash
docker compose exec api pytest
```

Локально через созданный `venv`:

```bash
./venv/bin/python -m pytest
```

## API

### Поиск документов

```http
GET /search?q=конкурс
```

Ответ:

```json
[
  {
    "id": 1,
    "text": "...",
    "created_date": "2019-07-25T12:42:13",
    "rubrics": ["VK-1603736028819866"]
  }
]
```

Возвращается максимум 20 документов, отсортированных по `created_date` от новых к старым.

### Удаление документа

```http
DELETE /documents/1
```

Ответ:

```json
{
  "id": 1,
  "deleted": true
}
```

Если документа нет, сервис возвращает `404`.

## Остановка

```bash
docker compose down
```

Остановка с удалением данных PostgreSQL и Elasticsearch:

```bash
docker compose down -v
```
