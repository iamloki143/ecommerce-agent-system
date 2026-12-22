from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user

from backend.app.schemas.cart import (
    CartItemAdd,
    CartItemUpdate,
    CartResponse
)

from backend.app.services.cart_service import (
    add_item_to_cart,
    get_cart,
    update_cart_item,
    remove_cart_item
)


router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


# Add a product to the cart
@router.post("/items", response_model=CartResponse)
def add_cart_item(
    item_data: CartItemAdd,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return add_item_to_cart(
            db=db,
            user_id=current_user.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity
        )

    except ValueError as error:
        message = str(error)

        if "not found" in message.lower() or "inactive" in message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )


# View the current user's cart
@router.get("/", response_model=CartResponse)
def view_cart(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return get_cart(
        db=db,
        user_id=current_user.id
    )


# Update cart item quantity
@router.patch("/items/{item_id}", response_model=CartResponse)
def update_cart_item_quantity(
    item_id: int,
    item_data: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return update_cart_item(
            db=db,
            user_id=current_user.id,
            item_id=item_id,
            quantity=item_data.quantity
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


# Remove an item from the cart
@router.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        remove_cart_item(
            db=db,
            user_id=current_user.id,
            item_id=item_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )