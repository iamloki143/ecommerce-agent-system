
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user, require_roles
from backend.app.models.user import User
from backend.app.models.product import Product
from backend.app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse,
)
from backend.app.services import inventory_service


router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.post("/", response_model=InventoryResponse, status_code=201)
def create_inventory(
    inventory_data: InventoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    product = db.query(Product).filter(
        Product.id == inventory_data.product_id,
        Product.is_active.is_(True)
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Active product not found"
        )

    if inventory_data.reserved_quantity > inventory_data.quantity:
        raise HTTPException(
            status_code=422,
            detail="Reserved quantity cannot exceed total quantity"
        )

    try:
        return inventory_service.create_inventory(db, inventory_data)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Inventory already exists for this product"
        )


@router.get("/", response_model=list[InventoryResponse])
def get_inventories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return inventory_service.get_inventories(db, skip, limit)


@router.get("/{product_id}", response_model=InventoryResponse)
def get_inventory(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inventory = inventory_service.get_inventory_by_product_id(
        db, product_id
    )

    if inventory is None:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    return inventory


@router.patch("/{product_id}", response_model=InventoryResponse)
def update_inventory(
    product_id: int,
    inventory_data: InventoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    inventory = inventory_service.get_inventory_by_product_id(
        db, product_id
    )

    if inventory is None:
        raise HTTPException(
            status_code=404,
            detail="Inventory not found"
        )

    try:
        return inventory_service.update_inventory(
            db, inventory, inventory_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )
