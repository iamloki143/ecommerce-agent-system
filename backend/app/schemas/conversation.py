
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# Request schema: Create a conversation
class ConversationCreate(BaseModel):
    subject: str | None = Field(
        default=None,
        max_length=200
    )


# Request schema: Update conversation status
class ConversationStatusUpdate(BaseModel):
    status: str


# Request schema: Send a message
class ConversationMessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=10000
    )


# Response schema: Conversation details
class ConversationResponse(BaseModel):
    id: int
    user_id: int
    subject: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Response schema: Individual conversation message
class ConversationMessageResponse(BaseModel):
    id: int
    conversation_id: int
    sender_type: str
    sender_name: str | None
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Response schema: AI response after processing a customer message
class SendMessageResponse(BaseModel):
    conversation_id: int
    customer_message: ConversationMessageResponse
    assistant_message: ConversationMessageResponse
    orchestration_result: dict[str, Any]
