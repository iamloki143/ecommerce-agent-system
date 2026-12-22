
from openai import AsyncOpenAI

from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)


# Disable tracing for local development.
set_tracing_disabled(True)


# Connect to the local Ollama server.
ollama_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)


# Configure the model.
model = OpenAIChatCompletionsModel(
    model="llama3.2:latest",
    openai_client=ollama_client,
)
