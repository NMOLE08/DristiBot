"""
Pydantic schemas for user-related API requests and responses.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Literal
from datetime import datetime


class UserRegisterRequest(BaseModel):
    """Request schema for user registration."""
    email: Optional[str] = None
    user_id: Optional[str] = None
    name: str
    password: str
    mode: Optional[Literal["blind", "adhd", "deaf"]] = None
    perception: Optional[Literal["blind", "adhd", "deaf"]] = None
    preferred_language: Literal["en", "hi", "kn"] = "en"
    interest_field: Optional[str] = None
    vibe: Optional[str] = None
    accessibility_prefs: Dict = {}
    
    class Config:
        extra = "allow"


class UserLoginRequest(BaseModel):
    """Request schema for user login."""
    email: Optional[str] = None
    user_id: Optional[str] = None
    password: str


class UserUpdateRequest(BaseModel):
    """Request schema for updating user preferences."""
    name: Optional[str] = None
    mode: Optional[Literal["blind", "adhd", "deaf"]] = None
    preferred_language: Optional[Literal["en", "hi", "kn"]] = None
    interest_field: Optional[str] = None
    accessibility_prefs: Optional[Dict] = None


class UserResponse(BaseModel):
    """Response schema for user data."""
    id: str
    email: str
    name: str
    mode: str
    preferred_language: str
    interest_field: str
    accessibility_prefs: Dict
    created_at: datetime
