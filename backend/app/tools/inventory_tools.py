
from agents import function_tool, RunContextWrapper
from sqlalchemy.orm import Session

from backend.app.db.session import SessionLocal
from backend.app.models.product import Product
from backend.app.services.inventory_service import (
    get_inventory_by_product_id
)


@function_tool
def get_product_inventory(
    ctx: RunContextWrapper,
    sku: str
) -> str:
    """
    Retrieve actual available inventory for a product
    using its SKU.

    Args:
        sku: The product SKU.
    """

    db: Session = SessionLocal()

    try:

        # 1. Find the product using its SKU.
        product = (
            db.query(Product)
            .filter(
                Product.sku == sku,
                Product.is_active.is_(True)
            )
            .first()
        )

        if not product:
            return f"No active product found with SKU {sku}."

        # 2. Retrieve its inventory record.
        inventory = get_inventory_by_product_id(
            db,
            product.id
        )

        if not inventory:
            return f"Inventory record not found for {product.name}."

        # 3. Calculate available quantity.
        available = (
            inventory.quantity -
            inventory.reserved_quantity
        )

        # 4. Return actual database information.
        return (
            f"Product: {product.name}\n"
            f"SKU: {product.sku}\n"
            f"Total Quantity: {inventory.quantity}\n"
            f"Reserved Quantity: {inventory.reserved_quantity}\n"
            f"Available Quantity: {available}"
        )

    except Exception:
        return "Unable to retrieve inventory information."

    finally:
        db.close()
