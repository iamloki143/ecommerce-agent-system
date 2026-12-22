
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product import Product
from backend.app.models.inventory import Inventory


# Convert an order and its items into a response dictionary.
def build_order_response(db: Session, order: Order):

    results = (
        db.query(OrderItem, Product)
        .join(Product, OrderItem.product_id == Product.id)
        .filter(OrderItem.order_id == order.id)
        .all()
    )

    items = []

    for order_item, product in results:

        line_total = order_item.unit_price * order_item.quantity

        items.append({
            "id": order_item.id,
            "product_id": order_item.product_id,
            "product_name": product.name,
            "sku": product.sku,
            "quantity": order_item.quantity,
            "unit_price": order_item.unit_price,
            "line_total": line_total
        })

    return {
        "id": order.id,
        "order_number": order.order_number,
        "user_id": order.user_id,
        "status": order.status,
        "total_amount": order.total_amount,
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "items": items
    }


# Checkout the customer's active cart.
def checkout_cart(db: Session, user_id: int):

    try:

        # 1. Find the customer's active cart.
        cart = (
            db.query(Cart)
            .filter(
                Cart.user_id == user_id,
                Cart.status == "active"
            )
            .with_for_update()
            .first()
        )

        if not cart:
            raise ValueError("Active cart not found")

        # 2. Retrieve cart items.
        cart_items = (
            db.query(CartItem)
            .filter(CartItem.cart_id == cart.id)
            .all()
        )

        if not cart_items:
            raise ValueError("Cannot checkout an empty cart")

        # 3. Validate products and lock inventory rows.
        order_items_data = []
        total_amount = Decimal("0.00")

        for cart_item in cart_items:

            product = (
                db.query(Product)
                .filter(
                    Product.id == cart_item.product_id,
                    Product.is_active.is_(True)
                )
                .first()
            )

            if not product:
                raise ValueError(
                    f"Product {cart_item.product_id} is unavailable"
                )

            inventory = (
                db.query(Inventory)
                .filter(
                    Inventory.product_id == cart_item.product_id
                )
                .with_for_update()
                .first()
            )

            if not inventory:
                raise ValueError(
                    f"Inventory not found for product {product.name}"
                )

            available_quantity = (
                inventory.quantity - inventory.reserved_quantity
            )

            if cart_item.quantity > available_quantity:
                raise ValueError(
                    f"Insufficient stock for {product.name}. "
                    f"Available: {available_quantity}"
                )

            # Save product details and price for the order.
            line_total = product.price * cart_item.quantity

            order_items_data.append({
                "product_id": product.id,
                "quantity": cart_item.quantity,
                "unit_price": product.price,
                "inventory": inventory
            })

            total_amount += line_total

        # 4. Create the order.
        order = Order(
            order_number=f"ORD-{uuid4().hex[:12].upper()}",
            user_id=user_id,
            status="pending",
            total_amount=total_amount
        )

        db.add(order)

        # Flush inserts the order and obtains its ID
        # without committing the transaction.
        db.flush()

        # 5. Create order items and reserve inventory.
        for item_data in order_items_data:

            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data["product_id"],
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"]
            )

            db.add(order_item)

            item_data["inventory"].reserved_quantity += (
                item_data["quantity"]
            )

        # 6. Mark the cart as checked out.
        cart.status = "checked_out"

        # 7. Commit everything together.
        db.commit()

        db.refresh(order)

        return build_order_response(db, order)

    except Exception:
        db.rollback()
        raise


# Retrieve all orders belonging to a customer.
def get_user_orders(db: Session, user_id: int):

    orders = (
        db.query(Order)
        .filter(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return [
        build_order_response(db, order)
        for order in orders
    ]


# Retrieve one specific order belonging to a customer.
def get_user_order_by_id(
    db: Session,
    user_id: int,
    order_id: int
):

    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.user_id == user_id
        )
        .first()
    )

    if not order:
        raise ValueError("Order not found")

    return build_order_response(db, order)
