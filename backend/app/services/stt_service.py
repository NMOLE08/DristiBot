"""
Speech-to-Text (STT) service using Whisper.
"""

from typing import Optional
import os
import torch
import numpy as np
from transformers import WhisperProcessor, WhisperForConditionalGeneration
import librosa
from app.core.logging_config import logger


class STTService:
    """Speech-to-text service using Whisper-small."""
    
    def __init__(self):
        self.enabled = False
        self.model = None
        self.processor = None
        self.model_path = "/Users/adityajadhav/Drishti/DristiBot/backend/models/whisper-small"
        
        try:
            if os.path.exists(self.model_path):
                logger.info(f"Loading Whisper model from {self.model_path}")
                self.processor = WhisperProcessor.from_pretrained(self.model_path)
                self.model = WhisperForConditionalGeneration.from_pretrained(self.model_path)
                self.model.eval()
                
                # Move to GPU if available
                if torch.cuda.is_available():
                    self.model = self.model.cuda()
                    logger.info("Whisper model loaded on GPU")
                elif torch.backends.mps.is_available():
                    self.model = self.model.to("mps")
                    logger.info("Whisper model loaded on Apple Silicon GPU")
                else:
                    logger.info("Whisper model loaded on CPU")
                
                self.enabled = True
                logger.info("STT Service initialized successfully with Whisper Small")
            else:
                logger.warning(f"Whisper model not found at {self.model_path}. STT will run in stub mode.")
                logger.info("STT Service initialized (STUB)")
        except Exception as e:
            logger.error(f"Failed to initialize Whisper model: {e}")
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
        if not self.enabled:
            logger.warning("STT called but not enabled (stub mode)")
            return "STT service not available. Please ensure Whisper model is downloaded."
        
        try:
            import io
            import tempfile
            
            # Save audio bytes to temporary file
            with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_audio:
                temp_audio.write(audio_bytes)
                temp_audio_path = temp_audio.name
            
            try:
                # Load audio using librosa (handles multiple formats including WebM)
                logger.info(f"Loading audio from temporary file: {temp_audio_path}")
                audio, sr = librosa.load(temp_audio_path, sr=16000, mono=True)
                
                logger.info(f"Audio loaded: sample_rate={sr}, duration={len(audio)/sr:.2f}s")
                
                return await self._transcribe_audio(audio, language_hint)
            
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass
            
        except Exception as e:
            logger.error(f"Error transcribing audio bytes: {e}")
            return f"Error transcribing audio: {str(e)}"
    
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
        if not self.enabled:
            logger.warning("STT called but not enabled (stub mode)")
            return "STT service not available. Please ensure Whisper model is downloaded."
        
        try:
            logger.info(f"Transcribing audio file: {audio_file_path}")
            
            # Load and preprocess audio
            audio, sr = librosa.load(audio_file_path, sr=16000, mono=True)
            
            return await self._transcribe_audio(audio, language_hint)
            
        except Exception as e:
            logger.error(f"Error transcribing audio file: {e}")
            return f"Error transcribing audio: {str(e)}"
    
    async def _transcribe_audio(self, audio, language_hint: Optional[str] = None) -> str:
        """Internal method to transcribe audio array."""
        try:
            # Validate audio has meaningful content (check RMS energy)
            rms = np.sqrt(np.mean(audio**2))
            if rms < 0.01:  # Very low energy - likely silence or noise
                logger.warning(f"Audio has very low energy (RMS={rms:.4f}), likely silence")
                return "I didn't catch that. Could you please repeat?"
            
            # Check for minimum duration (avoid very short clips)
            duration = len(audio) / 16000
            if duration < 0.5:  # Less than 0.5 seconds
                logger.warning(f"Audio too short ({duration:.2f}s), may not contain speech")
                return "Audio was too brief. Please speak for at least half a second."
            
            # Process audio
            inputs = self.processor(audio, sampling_rate=16000, return_tensors="pt")
            
            # Move to same device as model
            if torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}
            elif torch.backends.mps.is_available():
                inputs = {k: v.to("mps") for k, v in inputs.items()}
            
            # Set language if specified
            forced_decoder_ids = None
            if language_hint:
                forced_decoder_ids = self.processor.get_decoder_prompt_ids(
                    language=language_hint, 
                    task="transcribe"
                )
            
            # Generate transcription with temperature to reduce hallucinations
            with torch.no_grad():
                predicted_ids = self.model.generate(
                    inputs["input_features"],
                    forced_decoder_ids=forced_decoder_ids,
                    max_length=448,  # Limit output length
                    num_beams=5,  # Use beam search for better quality
                    temperature=0.0,  # Greedy decoding to reduce hallucinations
                )
            
            # Decode transcription
            transcription = self.processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
            
            # Detect and handle repetitive hallucinations
            words = transcription.split()
            if len(words) > 5:
                # Check if same word/phrase repeats too many times
                from collections import Counter
                word_counts = Counter(words)
                most_common_word, most_common_count = word_counts.most_common(1)[0]
                
                if most_common_count > len(words) * 0.5:  # More than 50% repetition
                    logger.warning(f"Detected repetitive transcription: '{most_common_word}' repeated {most_common_count} times")
                    return "I heard some background noise. Could you please repeat clearly?"
            
            logger.info(f"Transcription completed: {len(transcription)} characters, {len(words)} words")
            return transcription.strip()
            
        except Exception as e:
            logger.error(f"Error in transcription: {e}")
            raise
    
    async def translate_to_english(self, audio_bytes: bytes) -> str:
        """Transcribe audio in any language and translate to English using Whisper."""
        if not self.enabled:
            logger.warning("STT called but not enabled (stub mode)")
            return "STT service not available."
        
        try:
            import tempfile
            
            # Save audio bytes to temporary file
            with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_audio:
                temp_audio.write(audio_bytes)
                temp_audio_path = temp_audio.name
            
            try:
                # Load audio
                logger.info(f"Loading audio for translation from: {temp_audio_path}")
                audio, sr = librosa.load(temp_audio_path, sr=16000, mono=True)
                logger.info(f"Audio loaded: sample_rate={sr}, duration={len(audio)/sr:.2f}s")
                
                # Validate audio
                rms = np.sqrt(np.mean(audio**2))
                if rms < 0.01:
                    return "I didn't catch that. Could you please repeat?"
                
                # Process audio
                inputs = self.processor(audio, sampling_rate=16000, return_tensors="pt")
                
                # Move to device
                if torch.cuda.is_available():
                    inputs = {k: v.cuda() for k, v in inputs.items()}
                elif torch.backends.mps.is_available():
                    inputs = {k: v.to("mps") for k, v in inputs.items()}
                
                # Use Whisper's TRANSLATE task (automatically translates to English)
                forced_decoder_ids = self.processor.get_decoder_prompt_ids(
                    task="translate"  # This translates any language to English
                )
                
                # Generate translation
                with torch.no_grad():
                    predicted_ids = self.model.generate(
                        inputs["input_features"],
                        forced_decoder_ids=forced_decoder_ids,
                        max_length=448,
                        num_beams=5,
                        temperature=0.0
                    )
                
                # Decode English translation
                english_text = self.processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
                logger.info(f"Translated to English: {english_text[:100]}...")
                return english_text.strip()
            
            finally:
                # Cleanup
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass
        
        except Exception as e:
            logger.error(f"Error translating audio: {e}")
            return f"Error translating audio: {str(e)}"


# Global STT service instance
stt_service = STTService()
