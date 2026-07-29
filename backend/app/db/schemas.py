from datetime import datetime

from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """Payload for sending a new message to the chatbot."""

    content: str = Field(..., min_length=1, description="Message text content")
    session_id: str | None = Field(None, description="Optional chat session ID")


class MessageResponse(BaseModel):
    """Response schema for a single chat message."""

    id: str
    session_id: str
    role: str
    content: str
    timestamp: datetime

    model_config = {"from_attributes": True}


class SessionCreate(BaseModel):
    """Payload for creating a new session."""

    title: str | None = Field("New Conversation", description="Custom session title")


class SessionResponse(BaseModel):
    """Response schema for a chat session summary."""

    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionDetailResponse(SessionResponse):
    """Detailed response schema for a chat session including message history."""

    messages: list[MessageResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class ChatResponse(BaseModel):
    """Response schema after processing a user prompt."""

    session_id: str
    user_message: MessageResponse
    assistant_message: MessageResponse
