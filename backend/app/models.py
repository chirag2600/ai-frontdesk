"""Pydantic models for API requests/responses."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ChatRequest(BaseModel):
    """Chat message from widget."""
    client_id: str
    session_id: str
    message: str


class ChatResponse(BaseModel):
    """Chat response with citations."""
    response: str
    citations: list[dict] = Field(default_factory=list)  # [{"title": "...", "url": "..."}]
    session_id: str


class LeadData(BaseModel):
    """Lead capture data."""
    client_id: str
    name: str
    contact: str  # phone or email
    service: str
    area: str
    preferred_time: Optional[str] = None
    notes: Optional[str] = None


class WidgetConfig(BaseModel):
    """Widget config response."""
    business_name: str
    greeting: str
    tone: str
    brand_colors: dict
    logo_url: Optional[str]
    booking_url: Optional[str]
    fallback_contact: Optional[str]


class ConversationMessage(BaseModel):
    """Conversation history entry."""
    client_id: str
    session_id: str
    role: str  # "user" or "assistant"
    content: str
    created_at: datetime


class UsageLog(BaseModel):
    """Token usage tracking."""
    client_id: str
    session_id: str
    tokens_in: int
    tokens_out: int
    cost_usd: float
    created_at: datetime
