
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user

from backend.app.models.user import User

from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationStatusUpdate,
    ConversationMessageCreate,
    ConversationMessageResponse,
    SendMessageResponse,
)

from backend.app.services.conversation_service import (
    create_conversation,
    get_user_conversations,
    get_conversation_by_id,
    get_conversation_history,
    save_message,
    update_conversation_status,
)

from backend.app.services.conversation_memory import (
    build_conversation_memory,
)

from backend.app.agents.context import TechStoreContext

from backend.app.orchestration.orchestration_service import (
    handle_customer_request,
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


# --------------------------------------------------
# 1. Create a new conversation
# --------------------------------------------------

@router.post(
    "/",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_conversation(
    payload: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = create_conversation(
        db=db,
        user_id=current_user.id,
        subject=payload.subject
    )

    return conversation


# --------------------------------------------------
# 2. Get all conversations belonging to current user
# --------------------------------------------------

@router.get(
    "/",
    response_model=list[ConversationResponse]
)
def list_conversations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = get_user_conversations(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )

    return conversations


# --------------------------------------------------
# 3. Get a specific conversation
# --------------------------------------------------

@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse
)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = get_conversation_by_id(
        db=db,
        user_id=current_user.id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return conversation


# --------------------------------------------------
# 4. Get conversation message history
# --------------------------------------------------

@router.get(
    "/{conversation_id}/messages",
    response_model=list[ConversationMessageResponse]
)
def get_messages(
    conversation_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        messages = get_conversation_history(
            db=db,
            user_id=current_user.id,
            conversation_id=conversation_id,
            skip=skip,
            limit=limit
        )

        return messages

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


# --------------------------------------------------
# 5. Send a message to the AI multi-agent system
# --------------------------------------------------

@router.post(
    "/{conversation_id}/messages",
    response_model=SendMessageResponse
)
async def send_message(
    conversation_id: int,
    payload: ConversationMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Step 1: Verify conversation ownership and status

    conversation = get_conversation_by_id(
        db=db,
        user_id=current_user.id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    if conversation.status != "open":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This conversation is closed"
        )

    # Step 2: Retrieve previous conversation history

    conversation_memory = build_conversation_memory(
        db=db,
        user_id=current_user.id,
        conversation_id=conversation_id,
        limit=10
    )

    # Step 3: Save the customer's new message

    try:
        customer_message = save_message(
            db=db,
            user_id=current_user.id,
            conversation_id=conversation_id,
            sender_type="customer",
            sender_name=None,
            content=payload.content
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    # Step 4: Create context for the AI agents

    agent_context = TechStoreContext(
        user_id=current_user.id,
        role=current_user.role
    )

    # Step 5: Send the message and previous history
    # to the multi-agent orchestration system

    try:
        orchestration_result = await handle_customer_request(
            message=payload.content,
            context=agent_context,
            conversation_memory=conversation_memory,
            db=db,
            conversation_id=conversation_id
        )

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process your message through the AI agents"
        ) from error

    # Step 6: Extract the final response from the orchestrator

    assistant_response = orchestration_result.get("final_response")

    if not assistant_response:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The AI system did not generate a response"
        )

    # Step 7: Save the assistant's response

    assistant_message = save_message(
        db=db,
        user_id=current_user.id,
        conversation_id=conversation_id,
        sender_type="assistant",
        sender_name="TechStore AI Assistant",
        content=assistant_response
    )

    # Step 8: Return the conversation and orchestration result

    return SendMessageResponse(
        conversation_id=conversation_id,
        customer_message=customer_message,
        assistant_message=assistant_message,
        orchestration_result=orchestration_result
    )


# --------------------------------------------------
# 6. Update conversation status
# --------------------------------------------------

@router.patch(
    "/{conversation_id}/status",
    response_model=ConversationResponse
)
def change_conversation_status(
    conversation_id: int,
    payload: ConversationStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        conversation = update_conversation_status(
            db=db,
            user_id=current_user.id,
            conversation_id=conversation_id,
            status=payload.status
        )

        return conversation

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
