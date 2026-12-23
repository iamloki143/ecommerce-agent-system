import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)


# Load environment variables from the project .env file.
load_dotenv()

# Disable Agents SDK tracing for local development.
set_tracing_disabled(True)


# --------------------------------------------------
# 1. PROVIDER CONFIGURATION
# --------------------------------------------------

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama"
).lower().strip()


# --------------------------------------------------
# 2. MODEL CONFIGURATION
# --------------------------------------------------

if LLM_PROVIDER == "ollama":

    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434/v1"
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL",
        "llama3.2:latest"
    )

    client = AsyncOpenAI(
        base_url=OLLAMA_BASE_URL,
        api_key=os.getenv("OLLAMA_API_KEY", "ollama"),
    )

    model = OpenAIChatCompletionsModel(
        model=OLLAMA_MODEL,
        openai_client=client,
    )

    ACTIVE_MODEL = OLLAMA_MODEL


elif LLM_PROVIDER == "openai":

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is missing. "
            "Add it to your project .env file."
        )

    OPENAI_MODEL = os.getenv(
        "OPENAI_MODEL",
        "gpt-4.1-mini"
    )

    client = AsyncOpenAI(
        api_key=OPENAI_API_KEY,
    )

    model = OpenAIChatCompletionsModel(
        model=OPENAI_MODEL,
        openai_client=client,
    )

    ACTIVE_MODEL = OPENAI_MODEL


else:

    raise ValueError(
        f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}. "
        "Choose either 'ollama' or 'openai'."
    )


# --------------------------------------------------
# 3. ACTIVE CONFIGURATION INFORMATION
# --------------------------------------------------

print(
    f"TechStore AI Provider: {LLM_PROVIDER} | "
    f"Model: {ACTIVE_MODEL}"
)
