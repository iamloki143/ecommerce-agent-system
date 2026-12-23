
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
    5. Never invent database information.
    6. Flag refund and cancellation requests
       for human approval.
    7. Do not execute any database modifications.

    Prepare a structured assessment.
    """

    result = await Runner.run(
        manager_agent,
        manager_input,
        context=context
    )

    return str(result.final_output)
