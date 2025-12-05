"""
Pydantic models for User data validation and serialization.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Literal
from datetime import datetime


class UserBase(BaseModel):
    """Base user model with common fields."""
    email: EmailStr
    name: str
    mode: Literal["blind", "adhd", "deaf"]
    preferred_language: Literal["en", "hi", "kn"] = "en"
    interest_field: str
    accessibility_prefs: Dict = Field(default_factory=dict)


class UserCreate(UserBase):
    """Model for user creation."""
    password: str


class UserUpdate(BaseModel):
    """Model for user updates."""
    name: Optional[str] = None
    mode: Optional[Literal["blind", "adhd", "deaf"]] = None
    preferred_language: Optional[Literal["en", "hi", "kn"]] = None
    interest_field: Optional[str] = None
    accessibility_prefs: Optional[Dict] = None


class UserInDB(UserBase):
    """User model as stored in database."""
    id: str = Field(alias="_id")
    password_hash: str
    created_at: datetime
    memori_facts: Dict = Field(default_factory=dict)
    
    class Config:
        populate_by_name = True


class UserResponse(BaseModel):
    """User response model (public-facing)."""
    id: str
    email: EmailStr
    name: str
    mode: str
    preferred_language: str
    interest_field: str
    accessibility_prefs: Dict
    created_at: datetime
