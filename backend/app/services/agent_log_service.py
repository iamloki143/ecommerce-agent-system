
import logging

from sqlalchemy.orm import Session

from backend.app.models.agent_log import AgentLog


logger = logging.getLogger(__name__)


# --------------------------------------------------
# 1. Create an agent log
# --------------------------------------------------

def create_agent_log(
    db: Session,
    agent_name: str,
    action: str,
    input_data: dict | None = None,
    output_data: dict | None = None,
    status: str = "completed",
    error_message: str | None = None,
    conversation_id: int | None = None
) -> AgentLog | None:

    try:
        agent_log = AgentLog(
            conversation_id=conversation_id,
            agent_name=agent_name,
            action=action,
            input_data=input_data,
            output_data=output_data,
            status=status,
            error_message=error_message
        )

        db.add(agent_log)
        db.commit()
        db.refresh(agent_log)

        return agent_log

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to save agent log for %s",
            agent_name
        )

        return None


# --------------------------------------------------
# 2. Get all agent logs
# --------------------------------------------------

def get_agent_logs(
    db: Session,
    skip: int = 0,
    limit: int = 50
) -> list[AgentLog]:

    return (
        db.query(AgentLog)
        .order_by(
            AgentLog.created_at.desc(),
            AgentLog.id.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


# --------------------------------------------------
# 3. Get one agent log by ID
# --------------------------------------------------

def get_agent_log_by_id(
    db: Session,
    log_id: int
) -> AgentLog | None:

    return (
        db.query(AgentLog)
        .filter(AgentLog.id == log_id)
        .first()
    )


# --------------------------------------------------
# 4. Get agent logs for a conversation
# --------------------------------------------------

def get_agent_logs_by_conversation(
    db: Session,
    conversation_id: int
) -> list[AgentLog]:

    return (
        db.query(AgentLog)
        .filter(
            AgentLog.conversation_id == conversation_id
        )
        .order_by(
            AgentLog.created_at.asc(),
            AgentLog.id.asc()
        )
        .all()
    )
