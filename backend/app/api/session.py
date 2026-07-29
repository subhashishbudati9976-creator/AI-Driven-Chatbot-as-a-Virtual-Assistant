from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.db.database import get_db
from app.db.models import ChatSession
from app.db.schemas import SessionCreate, SessionDetailResponse, SessionResponse

logger = get_logger(__name__)

router = APIRouter(prefix="/sessions", tags=["Session Management"])


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Chat Session",
)
def create_session(payload: SessionCreate, db: Session = Depends(get_db)):  # noqa: B008
    """Create a new chat session."""
    logger.info(f"Creating new chat session with title '{payload.title}'")
    try:
        session = ChatSession(title=payload.title or "New Conversation")
        db.add(session)
        db.commit()
        db.refresh(session)
        logger.info(f"Successfully created session ID '{session.id}'")
        return session
    except Exception:
        db.rollback()
        logger.exception("Failed to create session")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create chat session.",
        )


@router.get("", response_model=list[SessionResponse], summary="List All Sessions")
def list_sessions(db: Session = Depends(get_db)):  # noqa: B008
    """List all available chat sessions ordered by most recently updated."""
    logger.debug("Fetching all chat sessions")
    sessions = db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
    return sessions


@router.get(
    "/{session_id}",
    response_model=SessionDetailResponse,
    summary="Get Session Details & Messages",
)
def get_session(session_id: str, db: Session = Depends(get_db)):  # noqa: B008
    """Fetch details and full message history for a specific session ID."""
    logger.debug(f"Fetching details for session ID '{session_id}'")
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        logger.warning(f"Session ID '{session_id}' not found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with ID '{session_id}' not found.",
        )
    return session


@router.delete(
    "/{session_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete Session"
)
def delete_session(session_id: str, db: Session = Depends(get_db)):  # noqa: B008
    """Delete a chat session and all associated messages."""
    logger.info(f"Deleting session ID '{session_id}'")
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        logger.warning(f"Session ID '{session_id}' not found for deletion")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session with ID '{session_id}' not found.",
        )
    db.delete(session)
    db.commit()
    logger.info(f"Session ID '{session_id}' successfully deleted")
