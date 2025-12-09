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
    audio: Optional[UploadFile] = File(None),
    is_first_interaction: Optional[bool] = Form(False),
    request_language_selection: Optional[bool] = Form(False),
    is_language_selection: Optional[bool] = Form(False)
):
    """
    Blind mode virtual assistant with multi-language support.
    Accepts audio input, transcribes, processes with AI, and returns audio response.
    
    Supports English, Hindi, and Kannada with dynamic language detection.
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
    
    # Get user's current language preference
    user_lang = user.get("preferred_language", "en")
    
    # Language-specific greetings and prompts
    initial_greetings = {
        "en": "Hello! Welcome to Drishtikosh. I'm Dristi, your intelligent learning assistant. To help you better, please tell me your preferred language. Say English for English, Hindi for Hindi, or Kannada for Kannada.",
        "hi": "नमस्ते! Drishtikosh में आपका स्वागत है। मैं Dristi, आपकी बुद्धिमान शिक्षण सहायक हूं। आपकी बेहतर मदद के लिए, कृपया अपनी पसंदीदा भाषा बताएं। English के लिए English, Hindi के लिए Hindi, या Kannada के लिए Kannada बोलें।",
        "kn": "ನಮಸ್ಕಾರ! Drishtikosh ಗೆ ಸುಸ್ವಾಗತ. ನಾನು Dristi, ನಿಮ್ಮ ಬುದ್ಧಿವಂತ ಕಲಿಕಾ ಸಹಾಯಕ. ನಿಮಗೆ ಉತ್ತಮವಾಗಿ ಸಹಾಯ ಮಾಡಲು, ದಯವಿಟ್ಟು ನಿಮ್ಮ ಆದ್ಯತೆಯ ಭಾಷೆಯನ್ನು ತಿಳಿಸಿ. English ಗಾಗಿ English, Hindi ಗಾಗಿ Hindi, ಅಥವಾ Kannada ಗಾಗಿ Kannada ಎಂದು ಹೇಳಿ."
    }
    
    language_confirmation = {
        "en": "Perfect! I'll speak to you in English. Now, what would you like to learn about today? I'm here to help you with any subject.",
        "hi": "बहुत बढ़िया! मैं आपसे Hindi में बात करूंगी। अब, आज आप क्या सीखना चाहेंगे? मैं आपकी किसी भी विषय में मदद के लिए यहां हूं।",
        "kn": "ಅದ್ಭುತ! ನಾನು ನಿಮ್ಮೊಂದಿಗೆ Kannada ನಲ್ಲಿ ಮಾತನಾಡುತ್ತೇನೆ. ಈಗ, ಇಂದು ನೀವು ಏನು ಕಲಿಯಲು ಬಯಸುತ್ತೀರಿ? ಯಾವುದೇ ವಿಷಯದಲ್ಲಿ ನಿಮಗೆ ಸಹಾಯ ಮಾಡಲು ನಾನು ಇಲ್ಲಿದ್ದೇನೆ."
    }
    
    # Check if this is the first interaction (initial greeting with language selection)
    if is_first_interaction and request_language_selection:
        # Play greeting in user's preferred language (Kannada, Hindi, or English)
        greeting_text = initial_greetings.get(user_lang, initial_greetings['en'])
        logger.info(f"First interaction greeting in language: {user_lang}")
        audio_url = await tts_service.synthesize_speech(
            text=greeting_text,
            language_code=user_lang
        )
        return {
            "session_id": session_id,
            "transcript": "",
            "answer": greeting_text,
            "audio_url": audio_url,
            "language": user_lang,
            "is_greeting": True,
            "awaiting_language_selection": True
        }
    
    # Transcribe audio input and translate to English for LLM processing
    transcript = None
    english_transcript = None
    detected_language = user_lang
    
    if audio:
        try:
            audio_bytes = await audio.read()
            # Use Whisper's built-in translation to convert any language to English
            english_transcript = await stt_service.translate_to_english(audio_bytes)
            logger.info(f"Translated to English: {english_transcript}")
            transcript = english_transcript  # Use English version for processing
            
            # Detect language selection or change requests
            if english_transcript:
                lower_text = english_transcript.lower()
                language_detected = False
                
                # Detect language keywords in English (Whisper already translated)
                if any(word in lower_text for word in ["english", "speak english", "change to english"]):
                    detected_language = "en"
                    language_detected = True
                elif any(word in lower_text for word in ["hindi", "change to hindi"]):
                    detected_language = "hi"
                    language_detected = True
                elif any(word in lower_text for word in ["kannada", "change to kannada"]):
                    detected_language = "kn"
                    language_detected = True
                
                # Handle language selection confirmation
                if language_detected and is_language_selection:
                    await db.users.update_one(
                        {"_id": user["_id"]},
                        {"$set": {"preferred_language": detected_language}}
                    )
                    user_lang = detected_language
                    logger.info(f"User selected language: {detected_language}")
                    
                    # Return language confirmation message
                    confirmation_text = language_confirmation.get(detected_language, language_confirmation["en"])
                    audio_url = await tts_service.synthesize_speech(
                        text=confirmation_text,
                        language_code=detected_language
                    )
                    return {
                        "session_id": session_id,
                        "transcript": transcript,
                        "answer": confirmation_text,
                        "audio_url": audio_url,
                        "language": detected_language,
                        "language_confirmed": True
                    }
                
                # Update user's language preference if changed during conversation
                elif language_detected and detected_language != user_lang:
                    await db.users.update_one(
                        {"_id": user["_id"]},
                        {"$set": {"preferred_language": detected_language}}
                    )
                    user_lang = detected_language
                    logger.info(f"Updated user language to: {detected_language}")
                    
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            transcript = greetings.get(user_lang, greetings["en"])
    else:
        transcript = "Hello, can you help me learn?"
    
    if not transcript or "Error" in transcript:
        transcript = "Hello"
    
    # Set memory scope
    memory_service.set_scope(user_id, session_id)
    
    # Simple English-only system instruction (transcript is already in English from Whisper)
    system_instruction = """You are Dristi, a warm learning assistant for visually impaired students.

Keep responses 40-80 words, be conversational and helpful.
Avoid visual words like 'see', 'look', 'watch'.
Use everyday examples to explain concepts clearly."""
    
    # Create English prompt (transcript is already translated to English)
    prompt = f"""Student's question: {transcript}

Answer directly and helpfully in 40-80 words."""
    
    # Generate AI response in English using Llama 3
    english_response = await llm_service.generate_content(
        prompt=prompt,
        system_instruction=system_instruction
    )
    
    logger.info(f"English LLM response: {english_response[:100]}...")
    
    # Translate English response to user's language (if not English)
    if user_lang == "en":
        response_text = english_response
    else:
        try:
            from deep_translator import GoogleTranslator
            
            # Map language codes to full names
            lang_map = {"hi": "hindi", "kn": "kannada"}
            target_lang = lang_map.get(user_lang, "hindi")
            
            translator = GoogleTranslator(source='english', target=target_lang)
            response_text = translator.translate(english_response)
            logger.info(f"Translated to {user_lang}: {response_text[:100]}...")
        except Exception as e:
            logger.error(f"Translation error: {e}. Using English response.")
            response_text = english_response
    
    # Ensure response is concise for clear audio (truncate if too long)
    words = response_text.split()
    if len(words) > 100:  # Hard limit for audio clarity
        response_text = ' '.join(words[:100]) + "..."
        logger.info(f"Response truncated to 100 words for audio clarity")
    
    logger.info(f"AI response generated ({user_lang}): {response_text[:100]}... (total: {len(words)} words)")
    
    # Convert response to speech in user's language
    audio_url = await tts_service.synthesize_speech(
        text=response_text,
        language_code=user_lang
    )
    
    return {
        "session_id": session_id,
        "transcript": transcript,
        "answer": response_text,
        "audio_url": audio_url,
        "language": user_lang,
        "is_greeting": False
    }
