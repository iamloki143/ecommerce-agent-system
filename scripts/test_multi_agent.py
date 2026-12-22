
import asyncio

from openai import AsyncOpenAI

from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled
)


async def main():

    set_tracing_disabled(True)

    # 1. Connect to Ollama
    ollama_client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"
    )

    # 2. Configure the LLM
    model = OpenAIChatCompletionsModel(
        model="llama3.2:latest",
        openai_client=ollama_client
    )

    # 3. Create Order Management Agent
    order_agent = Agent(
        name="Order Management Agent",
        instructions=(
            "You are an Order Management specialist "
            "for TechStore. Handle order-related questions. "
            "Ask for an order ID when necessary. "
            "Do not invent order records or statuses."
        ),
        model=model
    )

    # 4. Create Inventory Management Agent
    inventory_agent = Agent(
        name="Inventory Management Agent",
        instructions=(
            "You are an Inventory Management specialist "
            "for TechStore. Handle stock-related questions. "
            "Ask for a product name or SKU when necessary. "
            "Do not invent inventory quantities."
        ),
        model=model
    )

    # 5. Create Customer Support Agent
    support_agent = Agent(
        name="Customer Support Agent",
        instructions=(
            "You are a Customer Support specialist "
            "for TechStore. Handle general customer enquiries, "
            "product questions and support requests. "
            "Be polite and helpful. Do not invent store policies."
        ),
        model=model
    )

    # 6. Create Manager Agent
    manager_agent = Agent(
        name="Manager Agent",
        instructions=(
            "You are the central Manager Agent of TechStore. "
            "Understand the customer's request and delegate it "
            "to the appropriate specialist using handoffs. "

            "For order-related requests, use Order Management Agent. "
            "For stock-related requests, use Inventory Management Agent. "
            "For general enquiries, use Customer Support Agent. "

            "Do not handle specialist tasks yourself. "
            "Return the specialist's response to the customer."
        ),
        model=model,
        handoffs=[
            order_agent,
            inventory_agent,
            support_agent
        ]
    )

    try:

        # 7. Get customer request
        user_input = input("\nCustomer: ")

        # 8. Execute multi-agent workflow
        result = await Runner.run(
            manager_agent,
            user_input
        )

        print("\nTECHSTORE AI RESPONSE:")
        print(result.final_output)

        print("\nAGENT EXECUTION DETAILS:")
        print("Final responding agent:", result.last_agent.name)

    finally:
        await ollama_client.close()


if __name__ == "__main__":
    asyncio.run(main())
