
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user

from backend.app.schemas.order import OrderResponse

from backend.app.services.order_service import (
    checkout_cart,
    get_user_orders,
    get_user_order_by_id
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# Checkout the current user's cart.
@router.post(
    "/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def checkout(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return checkout_cart(
            db=db,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


# Get all orders belonging to the current user.
@router.get(
    "/",
    response_model=list[OrderResponse]
)
def list_orders(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return get_user_orders(
        db=db,
        user_id=current_user.id
    )


# Get a specific order belonging to the current user.
@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return get_user_order_by_id(
            db=db,
            user_id=current_user.id,
            order_id=order_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
