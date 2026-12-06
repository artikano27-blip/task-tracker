
import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas import TaskResponse
from app.schemas.user import UserShortResponse

ColumnTitle = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]

class ColumnCreate(BaseModel):
    title: ColumnTitle

class ColumnUpdate(BaseModel):
    title: ColumnTitle | None = None

class ColumnResponse(BaseModel):
    id: uuid.UUID
    title: str
    tasks: list[TaskResponse]=[]
    user_id: uuid.UUID
    position: int

    model_config = ConfigDict(from_attributes=True)

class ColumnMove(BaseModel):
    new_position: int = Field(ge=0)