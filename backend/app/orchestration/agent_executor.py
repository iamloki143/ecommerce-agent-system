
from agents import Runner

from backend.app.agents.order_agent import order_agent
from backend.app.agents.inventory_agent import inventory_agent
from backend.app.agents.payment_agent import payment_agent
from backend.app.agents.delivery_agent import delivery_agent
from backend.app.agents.policy_agent import policy_agent


# Registry connects agent names to actual Agent objects.
AGENT_REGISTRY = {
    "order_agent": order_agent,
    "inventory_agent": inventory_agent,
    "payment_agent": payment_agent,
    "delivery_agent": delivery_agent,
    "policy_agent": policy_agent,
}


async def execute_agents(selected_agents, message, context):
    """
    Executes selected specialist agents sequentially.

    Returns the execution results of all selected agents.
    """

    results = []

    for agent_name in selected_agents:

        agent = AGENT_REGISTRY.get(agent_name)

        if agent is None:
            results.append({
                "agent_name": agent_name,
                "status": "unavailable",
                "output": None,
                "error": f"{agent_name} has not been implemented yet."
            })
            continue

        try:

            result = await Runner.run(
                agent,
                message,
                context=context
            )

            results.append({
                "agent_name": agent_name,
                "status": "completed",
                "output": str(result.final_output),
                "error": None
            })

        except Exception as error:

            results.append({
                "agent_name": agent_name,
                "status": "failed",
                "output": None,
                "error": str(error)
            })

    return results
