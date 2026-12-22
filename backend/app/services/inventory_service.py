
from sqlalchemy.orm import Session

from backend.app.models.inventory import Inventory
from backend.app.schemas.inventory import InventoryCreate, InventoryUpdate


def create_inventory(db: Session, inventory_data: InventoryCreate):
    inventory = Inventory(
        product_id=inventory_data.product_id,
        quantity=inventory_data.quantity,
        reserved_quantity=inventory_data.reserved_quantity,
    )

    db.add(inventory)
    db.commit()
    db.refresh(inventory)

    return inventory


def get_inventories(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(Inventory)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_inventory_by_product_id(db: Session, product_id: int):
    return (
        db.query(Inventory)
        .filter(Inventory.product_id == product_id)
        .first()
    )


def update_inventory(
    db: Session,
    inventory: Inventory,
    inventory_data: InventoryUpdate
):
    update_data = inventory_data.model_dump(exclude_unset=True)

    new_quantity = update_data.get("quantity", inventory.quantity)
    new_reserved_quantity = update_data.get(
        "reserved_quantity", inventory.reserved_quantity
    )

    if new_reserved_quantity > new_quantity:
        raise ValueError(
            "Reserved quantity cannot exceed total quantity"
        )

    for field, value in update_data.items():
        setattr(inventory, field, value)

    db.commit()
    db.refresh(inventory)

    return inventory
