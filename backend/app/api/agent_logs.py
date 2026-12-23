
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import require_roles
from backend.app.models.user import User

from backend.app.schemas.agent_log import AgentLogResponse

from backend.app.services.agent_log_service import (
    get_agent_logs,
    get_agent_log_by_id,
    get_agent_logs_by_conversation,
)

router = APIRouter(
    prefix="/agent-logs",
    tags=["Agent Logs"]
)


# --------------------------------------------------
# 1. Get all agent logs
# --------------------------------------------------

@router.get(
    "/",
    response_model=list[AgentLogResponse]
)
def list_agent_logs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "support")
    )
):

    return get_agent_logs(
        db=db,
        skip=skip,
        limit=limit
    )


# --------------------------------------------------
# Get all agent logs for a conversation
# --------------------------------------------------

@router.get(
    "/conversation/{conversation_id}",
    response_model=list[AgentLogResponse]
)
def get_conversation_agent_logs(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "support")
    )
):

    logs = get_agent_logs_by_conversation(
        db=db,
        conversation_id=conversation_id
    )

    return logs

# --------------------------------------------------
# 2. Get a specific agent log
# --------------------------------------------------

@router.get(
    "/{log_id}",
    response_model=AgentLogResponse
)
def get_agent_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "support")
    )
):

    agent_log = get_agent_log_by_id(
        db=db,
        log_id=log_id
    )

    if not agent_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent log not found"
        )

    return agent_log
