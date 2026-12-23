
from agents import Runner
from sqlalchemy.orm import Session

from backend.app.agents.manager_agent import manager_agent
from backend.app.services.agent_log_service import create_agent_log


async def generate_manager_assessment(
    customer_message,
    collected_results,
    context,
    db: Session | None = None,
    conversation_id: int | None = None
):
    """
    Sends customer request and specialist findings
    to the Manager Agent for analysis.
    """

    manager_input = f"""
    CUSTOMER REQUEST:
    {customer_message}

    SPECIALIST EXECUTION RESULTS:
    {collected_results}

    INSTRUCTIONS:

    1. Analyse the customer request.

    2. Review all successful specialist results.

    3. Identify unavailable or failed agents.

    4. Identify missing or conflicting information.

    5. Never invent database information or policy conditions.

    6. Clearly distinguish between:
       - Verified order, payment, inventory or shipment information.
       - Policy information retrieved by the Policy Agent.
       - Information that still requires investigation.

    7. Flag refund and cancellation requests for human approval.

    8. A policy validation result is not an approval
       to perform an order operation.

    9. Do not claim that an order, refund, payment or
       shipment operation has been completed unless
       the relevant system confirms it.

    10. Do not execute database modifications.

    Prepare a structured assessment.
    """

    try:

        result = await Runner.run(
            manager_agent,
            manager_input,
            context=context
        )

        assessment = str(result.final_output)

        if db is not None:
            create_agent_log(
                db=db,
                conversation_id=conversation_id,
                agent_name="manager_agent",
                action="generate_manager_assessment",
                input_data={
                    "customer_message": customer_message,
                    "specialist_results": collected_results
                },
                output_data={
                    "assessment": assessment
                },
                status="completed"
            )

        return assessment

    except Exception as error:

        if db is not None:
            create_agent_log(
                db=db,
                conversation_id=conversation_id,
                agent_name="manager_agent",
                action="generate_manager_assessment",
                input_data={
                    "customer_message": customer_message
                },
                status="failed",
                error_message=str(error)
            )

        raise
