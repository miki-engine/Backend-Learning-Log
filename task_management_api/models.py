from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, StringConstraints


TitleStr = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=100,
        strip_whitespace=True,
    )
]

DescriptionStr = Annotated[
    str,
    StringConstraints(max_length=500)
]


class TaskCreate(BaseModel):
    title: TitleStr
    description: DescriptionStr | None = None


class Task(TaskCreate):
    id: int
    completed: bool = False
    created_at: datetime


class TaskUpdate(BaseModel):
    title: TitleStr | None = None
    description: DescriptionStr | None = None
    completed: bool = False