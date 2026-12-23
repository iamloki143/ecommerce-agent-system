
from sqlalchemy.orm import Session

from backend.app.services.conversation_service import (
    get_conversation_history
)


def build_conversation_memory(
    db: Session,
    user_id: int,
    conversation_id: int,
    limit: int = 10
) -> str:

    messages = get_conversation_history(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id,
        skip=0,
        limit=limit,
        latest_first=True
    )

    if not messages:
        return "This is the beginning of the conversation."

    memory_parts = []

    for message in messages:

        if message.sender_type == "customer":
            sender = "Customer"

        elif message.sender_type == "assistant":
            sender = "Assistant"

        elif message.sender_type == "agent":
            sender = message.sender_name or "Specialist Agent"

        else:
            sender = message.sender_name or "System"

        memory_parts.append(
            f"{sender}: {message.content}"
        )

    return "\n".join(memory_parts)


def build_memory_aware_message(
    conversation_memory: str,
    new_message: str
) -> str:

    return f"""
PREVIOUS CONVERSATION HISTORY:

{conversation_memory}

CURRENT CUSTOMER MESSAGE:

{new_message}

INSTRUCTIONS:

- Use previous conversation history to understand references.
- Do not ask the customer to repeat information already provided.
- Treat the current message as the latest request.
- Do not assume previous information is still valid if it may have changed.
- Never invent missing information.
"""
