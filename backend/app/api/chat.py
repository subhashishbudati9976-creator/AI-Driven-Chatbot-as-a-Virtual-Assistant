from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import ChatSession, ChatMessage
from app.db.schemas import MessageCreate, ChatResponse, MessageResponse
from app.services.gemini_service import gemini_service

router = APIRouter(prefix="/chat", tags=["Chat Execution"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK, summary="Send Message to Virtual Assistant")
async def chat_interaction(payload: MessageCreate, db: Session = Depends(get_db)):
    """
    Process a user prompt, submit to Google Gemini AI, and return AI assistant response.
    Persists user message and assistant reply in SQLite database.
    """
    if not payload.content or not payload.content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be empty."
        )

    clean_content = payload.content.strip()

    # 1. Obtain or create session
    session = None
    if payload.session_id:
        session = db.query(ChatSession).filter(ChatSession.id == payload.session_id).first()

    if not session:
        # Create new session if none provided or invalid ID
        title = clean_content[:35] + "..." if len(clean_content) > 35 else clean_content
        session = ChatSession(title=title)
        db.add(session)
        db.commit()
        db.refresh(session)
    elif session.title == "New Conversation":
        # Auto-update session title based on initial user prompt
        session.title = clean_content[:35] + "..." if len(clean_content) > 35 else clean_content

    # 2. Extract conversation context history for Gemini
    history = []
    for msg in session.messages:
        history.append({"role": msg.role, "content": msg.content})

    # 3. Store user message in DB
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=clean_content
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # 4. Generate AI response using Gemini service
    ai_reply_text = await gemini_service.generate_response(
        prompt=clean_content,
        chat_history=history
    )

    # 5. Store AI assistant response in DB
    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=ai_reply_text
    )
    db.add(assistant_msg)
    
    # Update session's updated_at timestamp
    session.updated_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(assistant_msg)

    return ChatResponse(
        session_id=session.id,
        user_message=MessageResponse.model_validate(user_msg),
        assistant_message=MessageResponse.model_validate(assistant_msg)
    )
