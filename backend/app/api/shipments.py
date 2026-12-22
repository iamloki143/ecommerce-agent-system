
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import (
    get_current_user,
    require_roles
)

from backend.app.schemas.shipment import (
    ShipmentCreate,
    ShipmentUpdate,
    ShipmentResponse
)

from backend.app.services.shipment_service import (
    create_shipment,
    get_shipment_by_id,
    get_user_shipments,
    update_shipment
)


router = APIRouter(
    prefix="/shipments",
    tags=["Shipments"]
)


# Customer creates a shipment for their paid order.
@router.post(
    "/orders/{order_id}",
    response_model=ShipmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order_shipment(
    order_id: int,
    shipment_data: ShipmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return create_shipment(
            db=db,
            user_id=current_user.id,
            order_id=order_id,
            shipping_address=shipment_data.shipping_address
        )

    except ValueError as error:
        message = str(error)

        if message == "Order not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Shipment already exists for this order"
        )


# Customer retrieves all their shipments.
@router.get(
    "/",
    response_model=list[ShipmentResponse]
)
def list_my_shipments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return get_user_shipments(
        db=db,
        user_id=current_user.id
    )


# Customer retrieves one of their shipments.
@router.get(
    "/{shipment_id}",
    response_model=ShipmentResponse
)
def get_my_shipment(
    shipment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        return get_shipment_by_id(
            db=db,
            user_id=current_user.id,
            shipment_id=shipment_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


# Admin/support updates tracking information and shipment status.
@router.patch(
    "/{shipment_id}",
    response_model=ShipmentResponse
)
def update_shipment_details(
    shipment_id: int,
    shipment_data: ShipmentUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "support"))
):

    try:
        return update_shipment(
            db=db,
            shipment_id=shipment_id,
            update_data=shipment_data.model_dump(
                exclude_unset=True
            )
        )

    except ValueError as error:
        message = str(error)

        if message == "Shipment not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tracking number already exists"
        )
