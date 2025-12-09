"""
Brain routes: Core learning endpoints for ADHD and Deaf modes.
Provides explanations, video explanations, image prompts, and quizzes.
"""

from fastapi import APIRouter, HTTPException, status
from bson import ObjectId

from app.schemas.brain_schemas import (
    ExplanationRequest, ExplanationResponse,
    VideoExplanationRequest, VideoExplanationResponse,
    ImageRequest, ImageResponse,
    QuizRequest, QuizResponse, QuizQuestion
)
from app.db.mongo import get_db
from app.services.llm_service import llm_service
from app.services.memory_service import memory_service
from app.services.tts_service import tts_service
from app.services.youtube_service import youtube_service
from app.core.logging_config import logger

router = APIRouter(prefix="/brain", tags=["Brain"])


@router.post("/explanation", response_model=ExplanationResponse)
async def get_explanation(request: ExplanationRequest):
    """
    Generate a mode-specific explanation for a topic.
    Works for ADHD and Deaf modes.
    """
    db = get_db()
    
    # Verify user and session exist
    try:
        user = await db.users.find_one({"_id": ObjectId(request.user_id)})
    except:
        user = await db.users.find_one({"_id": request.user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    mode = user["mode"]
    
    logger.info(f"Explanation request: topic='{request.topic}', mode={mode}")
    
    # Call LLM service (Local Llama 3)
    explanation_text = await llm_service.generate_explanation(
        topic=request.topic,
        mode=mode,
        context=request.context  # Pass context ID if needed, but service expects string content currently. 
                                # If request.context is an ID, we might need to fetch it here or update service.
                                # For now, assuming basic topic explanation.
    )
    
    # Set memory scope before storing
    memory_service.set_scope(request.user_id, request.session_id)
    
    # Store as resource
    await memory_service.store_resource(
        resource_type="explanation",
        topic=request.topic,
        content=explanation_text,
        meta={
            "language": request.language,
            "interest_field": request.interest_field
        }
    )
    
    # Generate TTS if requested and not deaf mode (Local MMS-TTS)
    audio_url = None
    if request.tts and mode != "deaf":
        audio_url = await tts_service.synthesize_speech(
            text=explanation_text,
            language_code=request.language
        )
    
    return ExplanationResponse(
        topic=request.topic,
        explanation=explanation_text,
        audio_url=audio_url
    )


@router.post("/video-explanation", response_model=VideoExplanationResponse)
async def get_video_explanation(request: VideoExplanationRequest):
    """
    Generate a mode-specific explanation for video content.
    """
    db = get_db()
    
    # Verify user
    try:
        user = await db.users.find_one({"_id": ObjectId(request.user_id)})
    except:
        user = await db.users.find_one({"_id": request.user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    mode = user["mode"]
    logger.info(f"Video explanation request: url='{request.youtube_url}', mode={mode}")
    
    # 1. Get transcript
    transcript = await youtube_service.get_transcript(request.youtube_url, request.language)
    
    if not transcript:
        # Fallback if no transcript available
        logger.warning(f"No transcript found for {request.youtube_url}")
        transcript = "No transcript available for this video. Please analyze based on the title and metadata."
    
    # 2. Generate explanation using LLM with transcript as context
    # We use the focus topic if provided, otherwise ask for a summary
    topic = request.focus_topic if request.focus_topic else "this video"
    
    explanation_text = await llm_service.generate_explanation(
        topic=topic,
        mode=mode,
        context=f"Video Transcript:\n{transcript[:15000]}" # Limit context size to avoid token limits
    )
    
    # 3. Store in memory
    memory_service.set_scope(request.user_id, request.session_id)
    await memory_service.store_resource(
        resource_type="video_explanation",
        topic=topic,
        content=explanation_text,
        meta={
            "youtube_url": request.youtube_url,
            "language": request.language,
            "interest_field": request.interest_field
        }
    )
    
    # 4. Generate TTS if requested
    audio_url = None
    if request.tts and mode != "deaf":
        audio_url = await tts_service.synthesize_speech(
            text=explanation_text,
            language_code=request.language
        )
        
    return VideoExplanationResponse(
        youtube_url=request.youtube_url,
        explanation=explanation_text,
        key_points=[], # LLM service could be updated to return key points separately
        audio_url=audio_url
    )


@router.post("/image", response_model=ImageResponse)
async def get_image_prompt(request: ImageRequest):
    """
    Generate an image description/prompt.
    Actual image generation is disabled/stubbed for now.
    """
    db = get_db()
    try:
        user = await db.users.find_one({"_id": ObjectId(request.user_id)})
    except:
        user = await db.users.find_one({"_id": request.user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    mode = user["mode"]
    
    logger.info(f"Image generation request: topic='{request.topic}', mode={mode}")
    
    # Generate image prompt using LLM
    image_prompt = await llm_service.generate_image_prompt(
        topic=request.topic,
        mode=mode
    )
    
    # STUB: Image generation disabled
    image_url = "/generated_images/placeholder.png" 
    
    return ImageResponse(
        topic=request.topic,
        image_prompt=image_prompt,
        image_url=image_url
    )


@router.post("/quiz", response_model=QuizResponse)
async def generate_quiz(request: QuizRequest):
    """
    Generate a mode-specific quiz based on explanation content.
    """
    db = get_db()
    
    # Verify user
    try:
        user = await db.users.find_one({"_id": ObjectId(request.user_id)})
    except:
        user = await db.users.find_one({"_id": request.user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    mode = user["mode"]
    
    logger.info(f"Quiz generation request: topic='{request.topic}', mode={mode}")
    
    # Generate quiz using LLM
    quiz_data = await llm_service.generate_quiz(
        topic=request.topic,
        explanation_text=request.explanation_text,
        num_questions=request.num_questions
    )
    
    # Convert to Pydantic models
    questions = []
    for q in quiz_data.get("questions", []):
        questions.append(QuizQuestion(
            question=q.get("question", ""),
            options=q.get("options", {}),
            correct_option=q.get("correct_option", "A"),
            explanation=q.get("explanation", "")
        ))
    
    # Fallback if empty
    if not questions:
        questions.append(QuizQuestion(
            question=f"What is the main concept of {request.topic}?",
            options={"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"},
            correct_option="A",
            explanation="This is a placeholder question."
        ))
    
    # Store quiz as resource
    await memory_service.store_resource(
        resource_type="quiz",
        topic=request.topic,
        content={"questions": [q.dict() for q in questions]},
        meta={
            "difficulty": request.difficulty,
            "num_questions": len(questions),
            "language": request.language
        }
    )
    
    # TTS if requested (quiz questions can be read aloud for ADHD)
    audio_url = None
    if request.tts and mode != "deaf":
        # Create a spoken version of the quiz
        spoken_quiz = f"Quiz on {request.topic}. {len(questions)} questions. "
        for i, q in enumerate(questions, 1):
            spoken_quiz += f"Question {i}: {q.question} "
        
        audio_url = await tts_service.synthesize_speech(
            text=spoken_quiz,
            language_code=request.language
        )
    
    return QuizResponse(
        topic=request.topic,
        questions=questions,
        audio_url=audio_url
    )
