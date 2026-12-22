
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# Customer's payment request
class PaymentCreate(BaseModel):
    payment_method: str = Field(
        min_length=2,
        max_length=40
    )


# Payment information returned to the frontend
class PaymentResponse(BaseModel):
    id: int
    order_id: int
    transaction_reference: str | None
    amount: Decimal
    payment_method: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
