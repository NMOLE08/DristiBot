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
    
    # Call LLM service
    explanation_text = await llm_service.call_gemini_with_memory(
        user_id=request.user_id,
        session_id=request.session_id,
        user_text=f"Explain {request.topic}",
        mode=mode,
        language=request.language,
        task_type="explanation",
        topic=request.topic,
        interest_field=request.interest_field
    )
    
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
    
    # Generate TTS if requested and not deaf mode
    audio_url = None
    if request.tts and mode != "deaf":
        audio_url = await tts_service.synthesize(
            text=explanation_text,
            language=request.language,
            session_id=request.session_id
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
    Extracts transcript and provides tailored explanation.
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
    
    logger.info(f"Video explanation request: url={request.youtube_url}, mode={mode}")
    
    # Get YouTube transcript
    transcript = await youtube_service.get_transcript(request.youtube_url, request.language)
    
    if not transcript:
        raise HTTPException(
            status_code=400, 
            detail="Could not extract transcript from video. Video may not have captions."
        )
    
    # Store transcript as resource
    await memory_service.store_resource(
        resource_type="video_transcript",
        topic=request.focus_topic or "Video content",
        content=transcript[:1000],  # Store truncated version
        meta={"youtube_url": request.youtube_url}
    )
    
    # Generate explanation using LLM
    # We'll embed the transcript context in the user_text
    user_prompt = f"Explain this video about {request.focus_topic or 'the content'}. Transcript: {transcript[:3000]}"
    
    explanation_text = await llm_service.call_gemini_with_memory(
        user_id=request.user_id,
        session_id=request.session_id,
        user_text=user_prompt,
        mode=mode,
        language=request.language,
        task_type="video_explanation",
        youtube_url=request.youtube_url,
        focus_topic=request.focus_topic or "General overview",
        interest_field=request.interest_field
    )
    
    # Store video explanation
    await memory_service.store_resource(
        resource_type="video_explanation",
        topic=request.focus_topic or "Video explanation",
        content=explanation_text,
        meta={
            "youtube_url": request.youtube_url,
            "language": request.language
        }
    )
    
    # Extract key points (simple heuristic: look for numbered or bulleted items)
    key_points = []
    lines = explanation_text.split('\n')
    for line in lines:
        if line.strip().startswith(('•', '-', '1.', '2.', '3.', '4.', '5.')):
            key_points.append(line.strip())
    
    # TTS if requested
    audio_url = None
    if request.tts and mode != "deaf":
        audio_url = await tts_service.synthesize(
            text=explanation_text,
            language=request.language,
            session_id=request.session_id
        )
    
    return VideoExplanationResponse(
        youtube_url=request.youtube_url,
        explanation=explanation_text,
        key_points=key_points[:5],  # Top 5
        audio_url=audio_url
    )


@router.post("/image", response_model=ImageResponse)
async def get_image_prompt(request: ImageRequest):
    """
    Generate an image description/prompt AND actual image for visual learning.
    Uses Vertex AI Imagen to create educational visuals.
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
    
    logger.info(f"Image generation request: topic='{request.topic}', mode={mode}")
    
    # Generate image prompt using LLM (detailed description for Imagen)
    image_prompt = await llm_service.call_gemini_with_memory(
        user_id=request.user_id,
        session_id=request.session_id,
        user_text=f"Create a detailed visual description for {request.topic}. {request.description or ''}",
        mode=mode,
        language=request.language,
        task_type="image",
        topic=request.topic,
        description=request.description or "",
        interest_field=request.interest_field
    )
    
    # Generate actual image using Imagen
    from app.services.image_service import image_service
    
    image_url = await image_service.generate_educational_image(
        topic=request.topic,
        description=image_prompt,
        mode=mode,
        interest_field=request.interest_field
    )
    
    # Store as resource
    await memory_service.store_resource(
        resource_type="image",
        topic=request.topic,
        content=image_prompt,
        meta={
            "language": request.language,
            "description": request.description,
            "image_url": image_url
        }
    )
    
    return ImageResponse(
        topic=request.topic,
        image_prompt=image_prompt,
        image_url=image_url  # Now returns actual image URL!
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
    
    logger.info(f"Quiz generation request: topic='{request.topic}', mode={mode}, num_q={request.num_questions}")
    
    # Generate quiz using LLM
    quiz_text = await llm_service.call_gemini_with_memory(
        user_id=request.user_id,
        session_id=request.session_id,
        user_text=f"Create a quiz on {request.topic}",
        mode=mode,
        language=request.language,
        task_type="quiz",
        topic=request.topic,
        explanation_text=request.explanation_text,
        difficulty=request.difficulty,
        num_questions=request.num_questions,
        interest_field=request.interest_field
    )
    
    # Parse quiz JSON
    quiz_data = await llm_service.parse_quiz_response(quiz_text)
    
    # Convert to Pydantic models
    questions = []
    for q in quiz_data.get("questions", []):
        questions.append(QuizQuestion(
            question=q.get("question", ""),
            options=q.get("options", {}),
            correct_option=q.get("correct_option", "A"),
            explanation=q.get("explanation", "")
        ))
    
    # If parsing failed, create a fallback question
    if not questions:
        logger.warning("Quiz parsing failed, creating fallback question")
        questions.append(QuizQuestion(
            question=f"What is the main concept of {request.topic}?",
            options={"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"},
            correct_option="A",
            explanation="This is a placeholder question. Quiz generation may have failed."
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
        
        audio_url = await tts_service.synthesize(
            text=spoken_quiz,
            language=request.language,
            session_id=request.session_id
        )
    
    return QuizResponse(
        topic=request.topic,
        questions=questions,
        audio_url=audio_url
    )
