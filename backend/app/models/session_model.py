"""
Pydantic models for Session data.
"""

from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime


class SessionBase(BaseModel):
    """Base session model."""
    user_id: str
    mode: Literal["blind", "adhd", "deaf"]


class SessionCreate(SessionBase):
    """Model for session creation."""
    pass


class SessionInDB(SessionBase):
    """Session model as stored in database."""
    id: str = Field(alias="_id")
    created_at: datetime
    last_activity_at: datetime
    status: Literal["active", "ended"] = "active"
    
    class Config:
        populate_by_name = True


class SessionResponse(BaseModel):
    """Session response model."""
    id: str
    user_id: str
    mode: str
    created_at: datetime
    last_activity_at: datetime
    status: str
