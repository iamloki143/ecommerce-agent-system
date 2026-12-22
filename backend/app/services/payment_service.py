
from sqlalchemy.orm import Session

from backend.app.models.order import Order
from backend.app.models.payment import Payment


# Create a pending payment record for an order.
def create_payment(
    db: Session,
    user_id: int,
    order_id: int,
    payment_method: str
):

    try:
        # 1. Find the customer's order and lock it.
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

        # 2. Only pending orders can start payment.
        if order.status != "pending":
            raise ValueError(
                "Payment cannot be initiated for this order status"
            )

        # 3. Check for an existing pending or successful payment.
        existing_payment = (
            db.query(Payment)
            .filter(
                Payment.order_id == order_id,
                Payment.status.in_(["pending", "success"])
            )
            .first()
        )

        if existing_payment:
            raise ValueError(
                "A pending or successful payment already exists for this order"
            )

        # 4. Create a pending payment.
        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            payment_method=payment_method,
            status="pending"
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise


# Retrieve a payment belonging to the current customer.
def get_payment_by_id(
    db: Session,
    user_id: int,
    payment_id: int
):

    payment = (
        db.query(Payment)
        .join(Order, Payment.order_id == Order.id)
        .filter(
            Payment.id == payment_id,
            Order.user_id == user_id
        )
        .first()
    )

    if not payment:
        raise ValueError("Payment not found")

    return payment


# Retrieve all payments belonging to the current customer.
def get_user_payments(
    db: Session,
    user_id: int
):

    payments = (
        db.query(Payment)
        .join(Order, Payment.order_id == Order.id)
        .filter(Order.user_id == user_id)
        .order_by(Payment.created_at.desc())
        .all()
    )

    return payments
