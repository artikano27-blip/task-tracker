import datetime
import uuid
from dataclasses import dataclass, field
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(max_length=5000)]

class TaskBase(BaseModel):
    label_text: str
    main_text: str = ""

class TaskCreate(BaseModel):
    label_text: Title
    main_text: Description = ""
    column_id: uuid.UUID

class TaskUpdate(BaseModel):
    label_text: Title | None = None
    main_text: Description | None = None
    is_completed: bool | None = None

class TaskResponse(TaskBase):
    id: uuid.UUID
    timestamp: datetime.datetime
    author_id: uuid.UUID
    column_id: uuid.UUID
    position: int
    is_completed: bool
    model_config = ConfigDict(from_attributes=True)

class TaskMove(BaseModel):
    target_column_id: uuid.UUID
    new_position: int = Field(ge=0)

@dataclass
class DailyTaskReport:
    created: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    completed: list[str] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)
    pending_count: int = 0