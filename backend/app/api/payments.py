
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user

from backend.app.schemas.payment import (
    PaymentCreate,
    PaymentResponse
)

from backend.app.services.payment_service import (
    create_payment,
    get_payment_by_id,
    get_user_payments
)


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# Create a pending payment for an order.
@router.post(
    "/orders/{order_id}",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED
)
def initiate_payment(
    order_id: int,
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return create_payment(
            db=db,
            user_id=current_user.id,
            order_id=order_id,
            payment_method=payment_data.payment_method
        )

    except ValueError as error:
        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )


# Get one payment.
@router.get(
    "/{payment_id}",
    response_model=PaymentResponse
)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return get_payment_by_id(
            db=db,
            user_id=current_user.id,
            payment_id=payment_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


# Get all payments belonging to the current customer.
@router.get(
    "/",
    response_model=list[PaymentResponse]
)
def list_payments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return get_user_payments(
        db=db,
        user_id=current_user.id
    )
