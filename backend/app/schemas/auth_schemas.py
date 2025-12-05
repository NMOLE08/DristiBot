"""
Pydantic schemas for authentication.
"""

from pydantic import BaseModel


class TokenResponse(BaseModel):
    """Response schema for token generation."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    mode: str


class TokenData(BaseModel):
    """Schema for token payload data."""
    user_id: str
    email: str
