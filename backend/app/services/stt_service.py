"""
Speech-to-Text (STT) service using Whisper.
Currently a STUB - to be implemented later.
"""

from typing import Optional
from app.core.logging_config import logger


class STTService:
    """Speech-to-text service using Whisper-small."""
    
    def __init__(self):
        # TODO: Initialize Whisper model
        # from transformers import pipeline
        # self.pipe = pipeline("automatic-speech-recognition", model="openai/whisper-small")
        logger.info("STT Service initialized (STUB)")
    
    async def transcribe(
        self, 
        audio_bytes: bytes, 
        language_hint: Optional[str] = None
    ) -> str:
        """
        Transcribe audio bytes to text.
        
        Args:
            audio_bytes: Audio file bytes
            language_hint: Optional language hint (e.g., "en", "hi")
            
        Returns:
            Transcribed text
        """
        
        # TODO: Implement actual transcription
        # For now, return a placeholder
        logger.warning("STT transcription called but not yet implemented")
        
        return "TODO: STT not implemented yet. This is placeholder transcribed text."
    
    async def transcribe_file(
        self, 
        audio_file_path: str, 
        language_hint: Optional[str] = None
    ) -> str:
        """
        Transcribe audio from a file path.
        
        Args:
            audio_file_path: Path to audio file
            language_hint: Optional language hint
            
        Returns:
            Transcribed text
        """
        
        # TODO: Implement file-based transcription
        logger.warning("STT file transcription called but not yet implemented")
        
        return "TODO: STT not implemented yet. This is placeholder transcribed text from file."


# Global STT service instance
stt_service = STTService()
