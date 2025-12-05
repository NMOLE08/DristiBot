"""
Text-to-Speech (TTS) service using Google Cloud Text-to-Speech.
Can be stubbed initially, interface is ready for implementation.
"""

from google.cloud import texttospeech
from typing import Optional
import os
import hashlib
from datetime import datetime

from app.core.config import settings
from app.core.logging_config import logger


class TTSService:
    """Text-to-speech service using Google Cloud TTS."""
    
    def __init__(self):
        try:
            self.client = texttospeech.TextToSpeechClient()
            logger.info("Google Cloud TTS initialized successfully")
            self.enabled = True
        except Exception as e:
            logger.warning(f"Google Cloud TTS initialization failed: {e}. TTS will be stubbed.")
            self.client = None
            self.enabled = False
        
        # Ensure audio output directory exists
        os.makedirs(settings.audio_output_dir, exist_ok=True)
    
    async def synthesize(
        self,
        text: str,
        language: str = "en",
        session_id: str = "",
        voice_gender: str = "NEUTRAL"
    ) -> str:
        """
        Convert text to speech and save as audio file.
        
        Args:
            text: Text to convert to speech
            language: Language code (en, hi, kn)
            session_id: Current session ID for file naming
            voice_gender: Voice gender (NEUTRAL, MALE, FEMALE)
            
        Returns:
            Path to the generated audio file (or URL)
        """
        
        if not self.enabled or not text:
            # Return stub/dummy path
            logger.warning("TTS called but not enabled or empty text")
            return "/audio/dummy.mp3"
        
        try:
            # Map language codes to Google Cloud TTS language codes
            language_map = {
                "en": "en-US",
                "hi": "hi-IN",
                "kn": "kn-IN"
            }
            
            lang_code = language_map.get(language, "en-US")
            
            # Set voice parameters
            voice = texttospeech.VoiceSelectionParams(
                language_code=lang_code,
                ssml_gender=getattr(texttospeech.SsmlVoiceGender, voice_gender)
            )
            
            # Set audio config
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0,  # Normal speed
                pitch=0.0
            )
            
            # Prepare synthesis input
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Call TTS API
            response = self.client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            # Generate filename
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"{session_id}_{timestamp}_{text_hash}.mp3"
            filepath = os.path.join(settings.audio_output_dir, filename)
            
            # Save audio file
            with open(filepath, "wb") as out:
                out.write(response.audio_content)
            
            logger.info(f"TTS audio generated: {filename}")
            
            # Return relative URL path
            return f"/audio/{filename}"
            
        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return "/audio/error.mp3"
    
    async def synthesize_ssml(
        self,
        ssml_text: str,
        language: str = "en",
        session_id: str = ""
    ) -> str:
        """
        Convert SSML (Speech Synthesis Markup Language) to speech.
        
        Args:
            ssml_text: SSML formatted text
            language: Language code
            session_id: Session ID
            
        Returns:
            Path to generated audio file
        """
        
        if not self.enabled:
            logger.warning("TTS SSML called but not enabled")
            return "/audio/dummy.mp3"
        
        # TODO: Implement SSML synthesis
        # Similar to synthesize() but using SynthesisInput(ssml=ssml_text)
        
        return "/audio/dummy_ssml.mp3"


# Global TTS service instance
tts_service = TTSService()
