
from agents import Runner

from backend.app.agents.context import TechStoreContext
from backend.app.agents.customer_support_agent import (
    customer_support_agent
)

from backend.app.orchestration.intent_classifier import (
    classify_intent
)

from backend.app.orchestration.agent_selector import (
    select_agents
)

from backend.app.orchestration.agent_executor import (
    execute_agents
)

from backend.app.orchestration.result_collector import (
    collect_results
)

from backend.app.orchestration.manager_orchestrator import (
    generate_manager_assessment
)


async def handle_customer_request(
    message: str,
    context: TechStoreContext
):
    """
    Coordinates the complete TechStore
    multi-agent customer support workflow.
    """

    # STEP 1: Understand customer intent.
    intents = classify_intent(message)

    # STEP 2: Select required specialist agents.
    selected_agents = select_agents(intents)

    # STEP 3: Execute specialist agents.
    agent_results = await execute_agents(
        selected_agents,
        message,
        context
    )

    # STEP 4: Collect specialist results.
    collected_results = collect_results(agent_results)

    # STEP 5: Manager analyses specialist findings.
    manager_assessment = await generate_manager_assessment(
        message,
        collected_results,
        context
    )

    # STEP 6: Customer Support prepares final response.
    support_input = f"""
    CUSTOMER MESSAGE:
    {message}

    MANAGER ASSESSMENT:
    {manager_assessment}

    Prepare a friendly and professional
    customer-facing response.

    Do not invent missing information.
    Do not claim any refund or cancellation
    has been completed.
    """

    support_result = await Runner.run(
        customer_support_agent,
        support_input,
        context=context
    )

    return {
        "customer_message": message,
        "detected_intents": intents,
        "selected_agents": selected_agents,
        "agent_results": agent_results,
        "collected_results": collected_results,
        "manager_assessment": manager_assessment,
        "final_response": str(support_result.final_output)
    }
