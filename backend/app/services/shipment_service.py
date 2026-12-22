
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.models.order import Order
from backend.app.models.payment import Payment
from backend.app.models.shipment import Shipment


# Create a shipment for a successfully paid order.
def create_shipment(
    db: Session,
    user_id: int,
    order_id: int,
    shipping_address: str
):

    try:
        # 1. Find the customer's order.
        order = (
            db.query(Order)
            .filter(
                Order.id == order_id,
                Order.user_id == user_id
            )
            .with_for_update()
            .first()
        )

        if not order:
            raise ValueError("Order not found")

        # 2. Check whether the order has a successful payment.
        successful_payment = (
            db.query(Payment)
            .filter(
                Payment.order_id == order_id,
                Payment.status == "success"
            )
            .first()
        )

        if not successful_payment:
            raise ValueError(
                "Shipment requires a successfully paid order"
            )

        # 3. Check whether a shipment already exists.
        existing_shipment = (
            db.query(Shipment)
            .filter(Shipment.order_id == order_id)
            .first()
        )

        if existing_shipment:
            raise ValueError(
                "A shipment already exists for this order"
            )

        # 4. Create shipment.
        shipment = Shipment(
            order_id=order_id,
            shipping_address=shipping_address,
            status="pending"
        )

        db.add(shipment)
        db.commit()
        db.refresh(shipment)

        return shipment

    except Exception:
        db.rollback()
        raise


# Retrieve one shipment belonging to a customer.
def get_shipment_by_id(
    db: Session,
    user_id: int,
    shipment_id: int
):

    shipment = (
        db.query(Shipment)
        .join(Order, Shipment.order_id == Order.id)
        .filter(
            Shipment.id == shipment_id,
            Order.user_id == user_id
        )
        .first()
    )

    if not shipment:
        raise ValueError("Shipment not found")

    return shipment


# Retrieve all shipments belonging to a customer.
def get_user_shipments(
    db: Session,
    user_id: int
):

    return (
        db.query(Shipment)
        .join(Order, Shipment.order_id == Order.id)
        .filter(Order.user_id == user_id)
        .order_by(Shipment.created_at.desc())
        .all()
    )


# Admin/support updates shipment tracking and status.
def update_shipment(
    db: Session,
    shipment_id: int,
    update_data: dict
):

    try:
        shipment = (
            db.query(Shipment)
            .filter(Shipment.id == shipment_id)
            .with_for_update()
            .first()
        )

        if not shipment:
            raise ValueError("Shipment not found")

        allowed_statuses = {
            "pending",
            "shipped",
            "delivered",
            "cancelled"
        }

        new_status = update_data.get("status")

        if new_status is not None:

            if new_status not in allowed_statuses:
                raise ValueError("Invalid shipment status")

            valid_transitions = {
                "pending": {"shipped", "cancelled"},
                "shipped": {"delivered", "cancelled"},
                "delivered": set(),
                "cancelled": set()
            }

            if new_status != shipment.status:
                if new_status not in valid_transitions.get(
                    shipment.status, set()
                ):
                    raise ValueError(
                        f"Cannot change shipment status "
                        f"from {shipment.status} to {new_status}"
                    )

                if new_status == "shipped":
                    if not update_data.get(
                        "tracking_number", shipment.tracking_number
                    ):
                        raise ValueError(
                            "Tracking number is required before shipping"
                        )

                    if not update_data.get(
                        "carrier", shipment.carrier
                    ):
                        raise ValueError(
                            "Carrier is required before shipping"
                        )

                    shipment.shipped_at = datetime.now(timezone.utc)

                elif new_status == "delivered":
                    shipment.delivered_at = datetime.now(timezone.utc)

                shipment.status = new_status

        # Update supplied tracking fields.
        for field in (
            "tracking_number",
            "carrier",
            "estimated_delivery"
        ):
            if field in update_data:
                setattr(shipment, field, update_data[field])

        db.commit()
        db.refresh(shipment)

        return shipment

    except Exception:
        db.rollback()
        raise
