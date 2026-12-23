
from agents import Runner
from sqlalchemy.orm import Session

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

from backend.app.services.agent_log_service import create_agent_log


async def handle_customer_request(
    message: str,
    context: TechStoreContext,
    conversation_memory: str | None = None,
    db: Session | None = None,
    conversation_id: int | None = None
):
    """
    Coordinates the complete TechStore multi-agent workflow.

    Previous conversation history is supplied as optional context.
    Agent execution details are stored in PostgreSQL.
    """

    # STEP 1: Prepare the message with previous conversation history.

    if conversation_memory:

        agent_message = f"""
        PREVIOUS CONVERSATION:
        {conversation_memory}

        CURRENT CUSTOMER MESSAGE:
        {message}

        Use the previous conversation to understand the
        customer's current request.

        Do not invent missing information.
        """

    else:
        agent_message = message

    # STEP 2: Understand the current customer intent.

    intents = classify_intent(message)

    # STEP 3: Select required specialist agents.

    selected_agents = select_agents(intents)

    # STEP 4: Execute specialist agents with conversation context.

    agent_results = await execute_agents(
        selected_agents=selected_agents,
        message=agent_message,
        context=context,
        db=db,
        conversation_id=conversation_id
    )

    # STEP 5: Collect specialist results.

    collected_results = collect_results(agent_results)

    # STEP 6: Manager analyses specialist findings.

    manager_assessment = await generate_manager_assessment(
        customer_message=agent_message,
        collected_results=collected_results,
        context=context,
        db=db,
        conversation_id=conversation_id
    )

    # STEP 7: Customer Support prepares final response.

    support_input = f"""
    CUSTOMER'S CURRENT MESSAGE:
    {message}

    PREVIOUS CONVERSATION:
    {conversation_memory or "No previous conversation available."}

    MANAGER ASSESSMENT:
    {manager_assessment}

    Prepare a friendly and professional customer-facing response.

    Use the conversation history when it helps understand
    the customer's request.

    Do not invent missing information.

    Do not claim any refund or cancellation has been completed
    unless the appropriate system confirms it.
    """

    try:

        support_result = await Runner.run(
            customer_support_agent,
            support_input,
            context=context
        )

        final_response = str(support_result.final_output)

        if db is not None:
            create_agent_log(
                db=db,
                conversation_id=conversation_id,
                agent_name="customer_support_agent",
                action="generate_customer_response",
                input_data={
                    "customer_message": message,
                    "manager_assessment": manager_assessment
                },
                output_data={
                    "response": final_response
                },
                status="completed"
            )

    except Exception as error:

        if db is not None:
            create_agent_log(
                db=db,
                conversation_id=conversation_id,
                agent_name="customer_support_agent",
                action="generate_customer_response",
                input_data={
                    "customer_message": message
                },
                status="failed",
                error_message=str(error)
            )

        raise

    # STEP 8: Return the complete orchestration result.

    return {
        "customer_message": message,
        "detected_intents": intents,
        "selected_agents": selected_agents,
        "agent_results": agent_results,
        "collected_results": collected_results,
        "manager_assessment": manager_assessment,
        "final_response": final_response
    }
