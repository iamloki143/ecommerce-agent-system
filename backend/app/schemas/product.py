
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None

    sku: str = Field(min_length=2, max_length=50)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    brand: str | None = Field(default=None, max_length=100)
    category_id: int = Field(gt=0)

    image_url: str | None = Field(default=None, max_length=500)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None

    sku: str | None = Field(default=None, min_length=2, max_length=50)
    price: Decimal | None = Field(
        default=None, gt=0, max_digits=10, decimal_places=2
    )

    brand: str | None = Field(default=None, max_length=100)
    category_id: int | None = Field(default=None, gt=0)

    image_url: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None

    sku: str
    price: Decimal

    brand: str | None
    category_id: int

    image_url: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
