"""
Pydantic models for Quiz Attempt data.
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Any
from datetime import datetime


class QuizAttemptBase(BaseModel):
    """Base quiz attempt model."""
    user_id: str
    quiz_resource_id: str
    answers: Dict[str, str]  # Question ID -> Selected option
    score: float


class QuizAttemptCreate(QuizAttemptBase):
    """Model for quiz attempt creation."""
    pass


class QuizAttemptInDB(QuizAttemptBase):
    """Quiz attempt model as stored in database."""
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True


class QuizAttemptResponse(BaseModel):
    """Quiz attempt response model."""
    id: str
    user_id: str
    quiz_resource_id: str
    answers: Dict[str, str]
    score: float
    created_at: datetime
