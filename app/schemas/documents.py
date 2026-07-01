from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    id: int
    text: str
    created_date: datetime
    rubrics: list[str]

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    id: int
    deleted: bool


class HealthResponse(BaseModel):
    status: str = Field(examples=["ok"])
