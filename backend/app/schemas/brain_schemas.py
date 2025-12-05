"""
Pydantic schemas for brain/learning-related API requests and responses.
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any, Literal


# Explanation Schemas
class ExplanationRequest(BaseModel):
    """Request schema for getting an explanation."""
    user_id: str
    session_id: str
    topic: str
    language: str = "en"
    interest_field: str
    context: Optional[str] = None
    tts: bool = False


class ExplanationResponse(BaseModel):
    """Response schema for explanation."""
    topic: str
    explanation: str
    audio_url: Optional[str] = None


# Video Explanation Schemas
class VideoExplanationRequest(BaseModel):
    """Request schema for video explanation."""
    user_id: str
    session_id: str
    youtube_url: str
    language: str = "en"
    interest_field: str
    focus_topic: Optional[str] = None
    tts: bool = False


class VideoExplanationResponse(BaseModel):
    """Response schema for video explanation."""
    youtube_url: str
    explanation: str
    key_points: List[str] = []
    audio_url: Optional[str] = None


# Image Schemas
class ImageRequest(BaseModel):
    """Request schema for generating an image prompt."""
    user_id: str
    session_id: str
    topic: str
    language: str = "en"
    interest_field: str
    description: Optional[str] = None


class ImageResponse(BaseModel):
    """Response schema for image prompt."""
    topic: str
    image_prompt: str
    image_url: Optional[str] = None  # For future when actual generation is implemented


# Quiz Schemas
class QuizQuestion(BaseModel):
    """Schema for a single quiz question."""
    question: str
    options: Dict[str, str]  # {"A": "option1", "B": "option2", ...}
    correct_option: str
    explanation: str


class QuizRequest(BaseModel):
    """Request schema for generating a quiz."""
    user_id: str
    session_id: str
    topic: str
    explanation_text: str
    num_questions: int = 5
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    language: str = "en"
    interest_field: str
    tts: bool = False


class QuizResponse(BaseModel):
    """Response schema for quiz."""
    topic: str
    questions: List[QuizQuestion]
    audio_url: Optional[str] = None


# Quiz Submission Schemas
class QuizSubmitRequest(BaseModel):
    """Request schema for submitting quiz answers."""
    user_id: str
    quiz_resource_id: str
    answers: Dict[str, str]  # Question index -> selected option


class QuizSubmitResponse(BaseModel):
    """Response schema for quiz submission."""
    quiz_attempt_id: str
    score: float
    total_questions: int
    correct_answers: int
    feedback: str
