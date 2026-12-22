from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.product import Product
from backend.app.models.inventory import Inventory


# Get the user's active cart.
# If one does not exist, create it.
def get_or_create_active_cart(db: Session, user_id: int) -> Cart:

    cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == user_id,
            Cart.status == "active"
        )
        .first()
    )

    if cart:
        return cart

    cart = Cart(user_id=user_id, status="active")

    db.add(cart)
    db.commit()
    db.refresh(cart)

    return cart


# Check whether enough stock is available.
def check_stock(db: Session, product_id: int, requested_quantity: int):

    inventory = (
        db.query(Inventory)
        .filter(Inventory.product_id == product_id)
        .first()
    )

    if not inventory:
        raise ValueError("Inventory record not found for this product")

    available_quantity = (
        inventory.quantity - inventory.reserved_quantity
    )

    if requested_quantity > available_quantity:
        raise ValueError(
            f"Only {available_quantity} units are currently available"
        )


# Add a product to the user's cart.
def add_item_to_cart(
    db: Session,
    user_id: int,
    product_id: int,
    quantity: int
):

    product = (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.is_active == True
        )
        .first()
    )

    if not product:
        raise ValueError("Product not found or inactive")

    cart = get_or_create_active_cart(db, user_id)

    existing_item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product_id
        )
        .first()
    )

    # Calculate the final quantity, including existing cart quantity.
    new_quantity = quantity

    if existing_item:
        new_quantity += existing_item.quantity

    check_stock(db, product_id, new_quantity)

    if existing_item:
        existing_item.quantity = new_quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity
        )

        db.add(cart_item)

    db.commit()

    return get_cart(db, user_id)


# Retrieve the cart with product information and subtotal.
def get_cart(db: Session, user_id: int):

    cart = get_or_create_active_cart(db, user_id)

    results = (
        db.query(CartItem, Product)
        .join(Product, CartItem.product_id == Product.id)
        .filter(CartItem.cart_id == cart.id)
        .all()
    )

    items = []
    subtotal = Decimal("0.00")

    for cart_item, product in results:

        line_total = product.price * cart_item.quantity

        items.append({
            "id": cart_item.id,
            "product_id": product.id,
            "product_name": product.name,
            "sku": product.sku,
            "unit_price": product.price,
            "quantity": cart_item.quantity,
            "line_total": line_total
        })

        subtotal += line_total

    return {
        "id": cart.id,
        "status": cart.status,
        "items": items,
        "subtotal": subtotal
    }


# Update the quantity of an existing cart item.
def update_cart_item(
    db: Session,
    user_id: int,
    item_id: int,
    quantity: int
):

    cart = get_or_create_active_cart(db, user_id)

    cart_item = (
        db.query(CartItem)
        .filter(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id
        )
        .first()
    )

    if not cart_item:
        raise ValueError("Cart item not found")

    check_stock(db, cart_item.product_id, quantity)

    cart_item.quantity = quantity

    db.commit()

    return get_cart(db, user_id)


# Remove an item from the user's cart.
def remove_cart_item(
    db: Session,
    user_id: int,
    item_id: int
):

    cart = get_or_create_active_cart(db, user_id)

    cart_item = (
        db.query(CartItem)
        .filter(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id
        )
        .first()
    )

    if not cart_item:
        raise ValueError("Cart item not found")

    db.delete(cart_item)
    db.commit()

    return True