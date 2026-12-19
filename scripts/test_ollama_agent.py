
import asyncio

from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled


async def main():

    set_tracing_disabled(True)

    ollama_client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"
    )

    model = OpenAIChatCompletionsModel(
        model="llama3.2:latest",
        openai_client=ollama_client
    )

    agent = Agent(
        name="Ecommerce Assistant",
        instructions=(
            "You are an e-commerce customer support assistant. "
            "Answer customer questions clearly and politely."
        ),
        model=model
    )

    result = await Runner.run(
        agent,
        "A customer asks: Where is my order?"
    )

    print("\nAI AGENT RESPONSE:")
    print(result.final_output)

    await ollama_client.close()


if __name__ == "__main__":
    asyncio.run(main())
