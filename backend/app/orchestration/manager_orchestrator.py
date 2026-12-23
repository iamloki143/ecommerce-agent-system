
from agents import Runner

from backend.app.agents.manager_agent import manager_agent


async def generate_manager_assessment(
    customer_message,
    collected_results,
    context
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

    result = await Runner.run(
        manager_agent,
        manager_input,
        context=context
    )

    return str(result.final_output)
