
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Customer's shipment creation request
class ShipmentCreate(BaseModel):
    shipping_address: str = Field(
        min_length=10,
        max_length=2000
    )


# Admin/support shipment update request
class ShipmentUpdate(BaseModel):
    tracking_number: str | None = Field(
        default=None,
        min_length=3,
        max_length=100
    )

    carrier: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    status: str | None = None

    estimated_delivery: datetime | None = None


# Shipment information returned to the frontend
class ShipmentResponse(BaseModel):
    id: int
    order_id: int
    tracking_number: str | None
    carrier: str | None
    status: str
    shipping_address: str
    estimated_delivery: datetime | None
    shipped_at: datetime | None
    delivered_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
