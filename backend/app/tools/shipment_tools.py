
import json

from agents import function_tool, RunContextWrapper

from backend.app.agents.context import TechStoreContext
from backend.app.db.session import SessionLocal

from backend.app.services.shipment_service import (
    get_user_shipments,
    get_shipment_by_id,
)


@function_tool
def get_customer_shipments(
    ctx: RunContextWrapper[TechStoreContext],
) -> str:
    """
    Retrieve all shipment records belonging to the authenticated customer.
    """

    user_id = ctx.context.user_id

    with SessionLocal() as db:
        shipments = get_user_shipments(
            db=db,
            user_id=user_id,
        )

        shipment_data = [
            {
                "shipment_id": shipment.id,
                "order_id": shipment.order_id,
                "tracking_number": shipment.tracking_number,
                "carrier": shipment.carrier,
                "status": shipment.status,
                "estimated_delivery": str(shipment.estimated_delivery),
                "shipped_at": str(shipment.shipped_at),
                "delivered_at": str(shipment.delivered_at),
            }
            for shipment in shipments
        ]

        return json.dumps(shipment_data)


@function_tool
def get_customer_shipment_details(
    ctx: RunContextWrapper[TechStoreContext],
    shipment_id: int,
) -> str:
    """
    Retrieve details of a specific shipment belonging to the authenticated customer.
    """

    user_id = ctx.context.user_id

    try:
        with SessionLocal() as db:
            shipment = get_shipment_by_id(
                db=db,
                user_id=user_id,
                shipment_id=shipment_id,
            )

            shipment_data = {
                "shipment_id": shipment.id,
                "order_id": shipment.order_id,
                "tracking_number": shipment.tracking_number,
                "carrier": shipment.carrier,
                "status": shipment.status,
                "estimated_delivery": str(shipment.estimated_delivery),
                "shipped_at": str(shipment.shipped_at),
                "delivered_at": str(shipment.delivered_at),
            }

            return json.dumps(shipment_data)

    except ValueError as error:
        return json.dumps({
            "error": str(error)
        })
