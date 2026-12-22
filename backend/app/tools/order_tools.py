
import json

from agents import function_tool, RunContextWrapper
from sqlalchemy.orm import Session

from backend.app.db.session import SessionLocal
from backend.app.services.order_service import (
    get_user_orders,
    get_user_order_by_id
)


@function_tool
def get_customer_orders(
    ctx: RunContextWrapper
) -> str:
    """
    Retrieve orders belonging to the authenticated
    TechStore customer.
    """

    db: Session = SessionLocal()

    try:

        # User ID comes from trusted application context.
        user_id = ctx.context.user_id

        orders = get_user_orders(db, user_id)

        if not orders:
            return "You currently have no orders."

        return json.dumps(orders, default=str)

    except Exception:
        return "Unable to retrieve your orders."

    finally:
        db.close()


@function_tool
def get_customer_order_details(
    ctx: RunContextWrapper,
    order_id: int
) -> str:
    """
    Retrieve details of a specific order
    belonging to the authenticated customer.

    Args:
        order_id: The order ID to retrieve.
    """

    db: Session = SessionLocal()

    try:

        user_id = ctx.context.user_id

        order = get_user_order_by_id(
            db,
            user_id,
            order_id
        )

        return json.dumps(order, default=str)

    except ValueError:
        return "Order not found or you do not have access to it."

    except Exception:
        return "Unable to retrieve order details."

    finally:
        db.close()
