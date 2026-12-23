
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.models.conversation import Conversation
from backend.app.models.conversation_message import ConversationMessage


# --------------------------------------------------
# 1. Create a conversation
# --------------------------------------------------

def create_conversation(
    db: Session,
    user_id: int,
    subject: str | None = None
) -> Conversation:

    conversation = Conversation(
        user_id=user_id,
        subject=subject,
        status="open"
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


# --------------------------------------------------
# 2. Get all conversations belonging to a user
# --------------------------------------------------

def get_user_conversations(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 50
) -> list[Conversation]:

    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# --------------------------------------------------
# 3. Get one conversation belonging to a user
# --------------------------------------------------

def get_conversation_by_id(
    db: Session,
    user_id: int,
    conversation_id: int
) -> Conversation | None:

    return (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        .first()
    )


# --------------------------------------------------
# 4. Save a message
# --------------------------------------------------

def save_message(
    db: Session,
    user_id: int,
    conversation_id: int,
    sender_type: str,
    content: str,
    sender_name: str | None = None
) -> ConversationMessage:

    conversation = get_conversation_by_id(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise ValueError("Conversation not found")

    if conversation.status != "open":
        raise ValueError("Cannot add messages to a closed conversation")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty")

    allowed_sender_types = {
        "customer",
        "assistant",
        "agent",
        "system"
    }

    if sender_type not in allowed_sender_types:
        raise ValueError("Invalid sender type")

    message = ConversationMessage(
        conversation_id=conversation_id,
        sender_type=sender_type,
        sender_name=sender_name,
        content=content.strip()
    )

    db.add(message)

    # Update conversation's last activity time
    conversation.updated_at = func.now()

    db.commit()
    db.refresh(message)

    return message


# --------------------------------------------------
# 5. Get conversation history
# --------------------------------------------------


def get_conversation_history(
    db: Session,
    user_id: int,
    conversation_id: int,
    skip: int = 0,
    limit: int = 100,
    latest_first: bool = False
) -> list[ConversationMessage]:

    conversation = get_conversation_by_id(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise ValueError("Conversation not found")

    query = (
        db.query(ConversationMessage)
        .filter(
            ConversationMessage.conversation_id == conversation_id
        )
    )

    if latest_first:
        query = query.order_by(
            ConversationMessage.created_at.desc(),
            ConversationMessage.id.desc()
        )
    else:
        query = query.order_by(
            ConversationMessage.created_at.asc(),
            ConversationMessage.id.asc()
        )

    messages = (
        query
        .offset(skip)
        .limit(limit)
        .all()
    )

    # Memory needs the selected recent messages
    # in chronological order.
    if latest_first:
        messages.reverse()

    return messages


# --------------------------------------------------
# 6. Update conversation status
# --------------------------------------------------

def update_conversation_status(
    db: Session,
    user_id: int,
    conversation_id: int,
    status: str
) -> Conversation:

    conversation = get_conversation_by_id(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise ValueError("Conversation not found")

    allowed_statuses = {"open", "closed"}

    if status not in allowed_statuses:
        raise ValueError("Invalid conversation status")

    conversation.status = status
    conversation.updated_at = func.now()

    db.commit()
    db.refresh(conversation)

    return conversation
