from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# Data required when adding a product to the cart
class CartItemAdd(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)


# Data required when changing cart item quantity
class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0)


# Individual item returned to the frontend
class CartItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    sku: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal


# Complete cart returned to the frontend
class CartResponse(BaseModel):
    id: int
    status: str
    items: list[CartItemResponse]
    subtotal: Decimal

    model_config = ConfigDict(from_attributes=True)