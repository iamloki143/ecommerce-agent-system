
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AgentLogResponse(BaseModel):
    id: int
    conversation_id: int | None
    agent_name: str
    action: str
    input_data: dict[str, Any] | None
    output_data: dict[str, Any] | None
    status: str
    error_message: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
