
import asyncio
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from agents import Runner

from backend.app.agents.context import TechStoreContext
from backend.app.agents.model_config import ollama_client
from backend.app.agents.policy_agent import policy_agent


async def main():

    context = TechStoreContext(
        user_id=1,
        role="customer"
    )

    print("===================================")
    print(" TECHSTORE POLICY AGENT")
    print("===================================")

    try:

        while True:

            question = input(
                "\nCustomer Question (type exit to quit): "
            ).strip()

            if question.lower() == "exit":
                break

            if not question:
                continue

            result = await Runner.run(
                policy_agent,
                question,
                context=context
            )

            print("\n========== POLICY AGENT RESPONSE ==========")

            print(result.final_output)

    finally:

        await ollama_client.close()


if __name__ == "__main__":
    asyncio.run(main())
