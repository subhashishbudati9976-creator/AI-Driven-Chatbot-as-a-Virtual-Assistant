from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import ChatSession
from app.db.schemas import SessionCreate, SessionResponse, SessionDetailResponse

router = APIRouter(prefix="/sessions", tags=["Session Management"])


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED, summary="Create Chat Session")
def create_session(payload: SessionCreate = SessionCreate(), db: Session = Depends(get_db)):
    """Create a new chat session."""
    session = ChatSession(title=payload.title or "New Conversation")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("", response_model=List[SessionResponse], summary="List All Sessions")
def list_sessions(db: Session = Depends(get_db)):
    """List all available chat sessions ordered by most recently updated."""
    sessions = db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
    return sessions


@router.get("/{session_id}", response_model=SessionDetailResponse, summary="Get Session Details & Messages")
def get_session(session_id: str, db: Session = Depends(get_db)):
    """Fetch details and full message history for a specific session ID."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with ID '{session_id}' not found."
        )
    return session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete Session")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    """Delete a chat session and all associated messages."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with ID '{session_id}' not found."
        )
    db.delete(session)
    db.commit()
    return None
