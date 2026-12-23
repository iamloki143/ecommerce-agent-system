
from agents import Runner
from sqlalchemy.orm import Session

from backend.app.agents.order_agent import order_agent
from backend.app.agents.inventory_agent import inventory_agent
from backend.app.agents.payment_agent import payment_agent
from backend.app.agents.delivery_agent import delivery_agent
from backend.app.agents.policy_agent import policy_agent

from backend.app.services.agent_log_service import create_agent_log


# Registry connects agent names to actual Agent objects.
AGENT_REGISTRY = {
    "order_agent": order_agent,
    "inventory_agent": inventory_agent,
    "payment_agent": payment_agent,
    "delivery_agent": delivery_agent,
    "policy_agent": policy_agent,
}


async def execute_agents(
    selected_agents,
    message,
    context,
    db: Session | None = None,
    conversation_id: int | None = None
):
    """
    Executes selected specialist agents sequentially.

    Saves each agent's execution result in PostgreSQL.
    """

    results = []

    for agent_name in selected_agents:

        agent = AGENT_REGISTRY.get(agent_name)

        if agent is None:

            error_message = (
                f"{agent_name} has not been implemented yet."
            )

            agent_result = {
                "agent_name": agent_name,
                "status": "unavailable",
                "output": None,
                "error": error_message
            }

            results.append(agent_result)

            if db is not None:
                create_agent_log(
                    db=db,
                    conversation_id=conversation_id,
                    agent_name=agent_name,
                    action="execute_customer_request",
                    input_data={"message": message},
                    output_data=None,
                    status="unavailable",
                    error_message=error_message
                )

            continue

        try:

            result = await Runner.run(
                agent,
                message,
                context=context
            )

            output = str(result.final_output)

            agent_result = {
                "agent_name": agent_name,
                "status": "completed",
                "output": output,
                "error": None
            }

            results.append(agent_result)

            if db is not None:
                create_agent_log(
                    db=db,
                    conversation_id=conversation_id,
                    agent_name=agent_name,
                    action="execute_customer_request",
                    input_data={"message": message},
                    output_data={"response": output},
                    status="completed"
                )

        except Exception as error:

            error_message = str(error)

            agent_result = {
                "agent_name": agent_name,
                "status": "failed",
                "output": None,
                "error": error_message
            }

            results.append(agent_result)

            if db is not None:
                create_agent_log(
                    db=db,
                    conversation_id=conversation_id,
                    agent_name=agent_name,
                    action="execute_customer_request",
                    input_data={"message": message},
                    output_data=None,
                    status="failed",
                    error_message=error_message
                )

    return results
