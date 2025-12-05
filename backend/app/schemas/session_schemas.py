"""
Pydantic schemas for session-related API requests and responses.
"""

from pydantic import BaseModel
from typing import Literal
from datetime import datetime


class SessionStartRequest(BaseModel):
    """Request schema for starting a session."""
    user_id: str


class SessionResponse(BaseModel):
    """Response schema for session data."""
    id: str
    user_id: str
    mode: str
    created_at: datetime
    last_activity_at: datetime
    status: str


class SessionEndRequest(BaseModel):
    """Request schema for ending a session."""
    session_id: str
