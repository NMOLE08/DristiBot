"""
Pydantic models for Resource data.
"""

from pydantic import BaseModel, Field
from typing import Any, Dict, Literal, Optional
from datetime import datetime


class ResourceBase(BaseModel):
    """Base resource model."""
    user_id: str
    session_id: str
    type: Literal["explanation", "video_transcript", "video_explanation", "image", "quiz"]
    topic: str
    content: Any  # Can be string or dict
    meta: Dict = Field(default_factory=dict)


class ResourceCreate(ResourceBase):
    """Model for resource creation."""
    pass


class ResourceInDB(ResourceBase):
    """Resource model as stored in database."""
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True


class ResourceResponse(BaseModel):
    """Resource response model."""
    id: str
    user_id: str
    session_id: str
    type: str
    topic: str
    content: Any
    meta: Dict
    created_at: datetime
