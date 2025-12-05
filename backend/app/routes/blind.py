"""
Blind mode assistant route.
Audio-based interaction with STT/TTS (currently stubbed).
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
from bson import ObjectId

from app.db.mongo import get_db
from app.services.stt_service import stt_service
from app.services.tts_service import tts_service
from app.services.llm_service import llm_service
from app.services.memory_service import memory_service
from app.core.logging_config import logger

router = APIRouter(tags=["Blind Mode"])


@router.post("/session/{session_id}/blind-assistant")
async def blind_assistant(
    session_id: str,
    user_id: str = Form(...),
    audio: Optional[UploadFile] = File(None)
):
    """
    Blind mode virtual assistant.
    Accepts audio input, transcribes, processes with AI, and returns audio response.
    
    Currently using STUBS for STT/TTS - to be fully implemented later.
    """
    db = get_db()
    
    # Verify user and session
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        user = await db.users.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        session = await db.sessions.find_one({"_id": ObjectId(session_id)})
    except:
        session = await db.sessions.find_one({"_id": session_id})
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    logger.info(f"Blind assistant request: session={session_id}, user={user_id}")
    
    # Transcribe audio input (STUB)
    if audio:
        audio_bytes = await audio.read()
        transcript = await stt_service.transcribe(
            audio_bytes,
            language_hint=user.get("preferred_language", "en")
        )
    else:
        # If no audio provided, use a test query
        transcript = "Hello, can you help me learn?"
    
    logger.info(f"Transcribed text (stub): {transcript}")
    
    # Set memory scope
    memory_service.set_scope(user_id, session_id)
    
    # Get AI response using blind assistant prompt
    response_text = await llm_service.call_gemini_with_memory(
        user_id=user_id,
        session_id=session_id,
        user_text=transcript,
        mode="blind",
        language=user.get("preferred_language", "en"),
        task_type="blind_assistant"
    )
    
    logger.info(f"AI response generated: {response_text[:100]}...")
    
    # Convert response to speech (STUB)
    audio_url = await tts_service.synthesize(
        text=response_text,
        language=user.get("preferred_language", "en"),
        session_id=session_id
    )
    
    return {
        "session_id": session_id,
        "transcript": transcript,
        "answer": response_text,
        "audio_url": audio_url,
        "note": "STT/TTS are currently stubbed - full implementation pending"
    }
