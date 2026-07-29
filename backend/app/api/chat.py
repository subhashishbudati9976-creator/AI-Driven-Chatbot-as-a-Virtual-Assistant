from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.db.database import get_db
from app.db.models import ChatMessage, ChatSession
from app.db.schemas import ChatResponse, MessageCreate, MessageResponse
from app.services.gemini_service import gemini_service

logger = get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat Execution"])


@router.post(
    "",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Send Message to Virtual Assistant",
)
async def chat_interaction(payload: MessageCreate, db: Session = Depends(get_db)):  # noqa: B008
    """
    Process a user prompt, submit to Google Gemini AI, and return AI assistant response.
    Persists user message and assistant reply in database with chat session context.
    """
    if not payload.content or not payload.content.strip():
        logger.warning("Received chat request with empty message content.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be empty.",
        )

    clean_content = payload.content.strip()
    logger.info(
        f"Processing chat request (session_id={payload.session_id}, prompt_len={len(clean_content)})"
    )

    try:
        # 1. Obtain or create session
        session = None
        if payload.session_id:
            session = (
                db.query(ChatSession)
                .filter(ChatSession.id == payload.session_id)
                .first()
            )

        if not session:
            # Create new session if none provided or invalid ID
            title = (
                clean_content[:35] + "..." if len(clean_content) > 35 else clean_content
            )
            session = ChatSession(title=title)
            db.add(session)
            db.commit()
            db.refresh(session)
            logger.info(f"Created new ChatSession with ID '{session.id}'")
        elif session.title == "New Conversation":
            # Auto-update session title based on initial user prompt
            session.title = (
                clean_content[:35] + "..." if len(clean_content) > 35 else clean_content
            )  # type: ignore[assignment]

        # 2. Extract conversation context history for Gemini
        history = []
        for msg in session.messages:
            history.append({"role": msg.role, "content": msg.content})

        # 3. Store user message in DB
        user_msg = ChatMessage(
            session_id=session.id, role="user", content=clean_content
        )
        db.add(user_msg)
        db.commit()
        db.refresh(user_msg)

        # 4. Generate AI response using Gemini service
        logger.info(
            f"Sending prompt to Gemini AI service with {len(history)} historical messages."
        )
        ai_reply_text = await gemini_service.generate_response(
            prompt=clean_content, chat_history=history
        )

        # 5. Store AI assistant response in DB
        assistant_msg = ChatMessage(
            session_id=session.id, role="assistant", content=ai_reply_text
        )
        db.add(assistant_msg)

        # Update session's updated_at timestamp
        session.updated_at = datetime.now(timezone.utc)  # type: ignore[assignment]

        db.commit()
        db.refresh(assistant_msg)

        logger.info(
            f"Chat interaction completed successfully for session '{session.id}'"
        )

        return ChatResponse(
            session_id=str(session.id),
            user_message=MessageResponse.model_validate(user_msg),
            assistant_message=MessageResponse.model_validate(assistant_msg),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error handling chat interaction")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing your message: {e!s}",
        )
