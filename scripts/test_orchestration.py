
import asyncio
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from backend.app.agents.context import TechStoreContext
from backend.app.agents.model_config import ollama_client

from backend.app.orchestration.orchestration_service import (
    handle_customer_request
)


async def main():

    # Use an existing customer ID from your database.
    user_id = int(input("Enter customer user ID: "))

    context = TechStoreContext(
        user_id=user_id,
        role="customer"
    )

    message = input("\nCustomer: ")

    try:

        result = await handle_customer_request(
            message=message,
            context=context
        )

        print("\n========== ORCHESTRATION RESULTS ==========")

        print("\n1. DETECTED INTENTS")
        print(result["detected_intents"])

        print("\n2. SELECTED AGENTS")
        print(result["selected_agents"])

        print("\n3. SPECIALIST AGENT RESULTS")

        for agent in result["agent_results"]:

            print(f"\nAgent: {agent['agent_name']}")
            print(f"Status: {agent['status']}")
            print(f"Output: {agent['output']}")
            print(f"Error: {agent['error']}")

        print("\n4. RESULT SUMMARY")
        print(result["collected_results"])

        print("\n5. MANAGER ASSESSMENT")
        print(result["manager_assessment"])

        print("\n6. FINAL CUSTOMER RESPONSE")
        print(result["final_response"])

    finally:
        await ollama_client.close()


if __name__ == "__main__":
    asyncio.run(main())
