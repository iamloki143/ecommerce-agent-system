
from typing import List


def select_agents(intents: List[str]) -> List[str]:
    """
    Selects the specialist agents required
    based on the detected customer intents.
    """

    intent_agent_mapping = {
        "order": ["order_agent"],

        "inventory": ["inventory_agent"],

        "payment": ["payment_agent"],

        "delivery": ["delivery_agent"],

        "policy": ["policy_agent"],

        "refund": [
            "order_agent",
            "policy_agent",
        ],

        "cancellation": [
            "order_agent",
            "policy_agent",
        ],
    }

    selected_agents = []

    for intent in intents:

        required_agents = intent_agent_mapping.get(intent, [])

        for agent in required_agents:

            if agent not in selected_agents:
                selected_agents.append(agent)

    return selected_agents
