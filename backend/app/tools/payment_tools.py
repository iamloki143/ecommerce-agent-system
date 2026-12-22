
import json

from agents import function_tool, RunContextWrapper

from backend.app.agents.context import TechStoreContext
from backend.app.db.session import SessionLocal

from backend.app.services.payment_service import (
    get_user_payments,
    get_payment_by_id,
)


@function_tool
def get_customer_payments(
    ctx: RunContextWrapper[TechStoreContext],
) -> str:
    """
    Retrieve all payment records belonging to the authenticated customer.
    """

    user_id = ctx.context.user_id

    with SessionLocal() as db:
        payments = get_user_payments(
            db=db,
            user_id=user_id,
        )

        payment_data = [
            {
                "payment_id": payment.id,
                "order_id": payment.order_id,
                "amount": str(payment.amount),
                "payment_method": payment.payment_method,
                "status": payment.status,
                "transaction_reference": payment.transaction_reference,
                "created_at": str(payment.created_at),
            }
            for payment in payments
        ]

        return json.dumps(payment_data)


@function_tool
def get_customer_payment_details(
    ctx: RunContextWrapper[TechStoreContext],
    payment_id: int,
) -> str:
    """
    Retrieve details of a specific payment belonging to the authenticated customer.
    """

    user_id = ctx.context.user_id

    try:
        with SessionLocal() as db:
            payment = get_payment_by_id(
                db=db,
                user_id=user_id,
                payment_id=payment_id,
            )

            payment_data = {
                "payment_id": payment.id,
                "order_id": payment.order_id,
                "amount": str(payment.amount),
                "payment_method": payment.payment_method,
                "status": payment.status,
                "transaction_reference": payment.transaction_reference,
                "created_at": str(payment.created_at),
            }

            return json.dumps(payment_data)

    except ValueError as error:
        return json.dumps({
            "error": str(error)
        })
