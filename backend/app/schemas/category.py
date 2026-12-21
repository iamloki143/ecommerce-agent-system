
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Used when creating a new category
class CategoryCreate(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = None


# Used when updating an existing category
class CategoryUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    description: str | None = None

    is_active: bool | None = None


# Used when returning category information
class CategoryResponse(BaseModel):

    id: int
    name: str
    description: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
