from datetime import datetime
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator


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


class TaskUpdate(BaseModel):
    title: TitleStr | None = None
    description: DescriptionStr | None = None
    completed: bool | None = None

    @model_validator(mode="after")
    def validate_non_nullable_fields(self) -> Self:
        for field_name in self.model_fields_set - {"description"}:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be None")
        return self


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: TitleStr
    description: DescriptionStr | None
    completed: bool
    created_at: datetime
