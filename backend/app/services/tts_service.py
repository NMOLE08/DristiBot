import os
import logging
import torch
from transformers import VitsModel, AutoTokenizer
import scipy.io.wavfile
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("drishtikosh")

from app.core.config import settings

class TTSService:
    """Service for Text-to-Speech using local MMS-TTS (English, Hindi, Kannada)."""

    def __init__(self):
        self.output_dir = settings.audio_output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define paths for all language models
        self.base_path = "/Users/adityajadhav/Drishti/DristiBot/backend/models"
        self.model_paths = {
            "en": os.path.join(self.base_path, "mms-tts-eng"),
            "hi": os.path.join(self.base_path, "mms-tts-hin"),
            "kn": os.path.join(self.base_path, "mms-tts-kan"),
            "kan": os.path.join(self.base_path, "mms-tts-kan"),  # Alternative code for Kannada
        }
        
        # Cache for loaded models
        self.models = {}
        self.tokenizers = {}
        self.device = "cpu"
        
        # Determine device
        if torch.cuda.is_available():
            self.device = "cuda"
            logger.info("Using CUDA GPU for TTS")
        elif torch.backends.mps.is_available():
            self.device = "mps"
            logger.info("Using Apple Silicon GPU for TTS")
        else:
            logger.info("Using CPU for TTS")
        
        # Pre-load English model (most commonly used)
        self._load_model("en")
        
        logger.info("MMS-TTS Service initialized with multi-language support (en, hi, kn)")

    def _load_model(self, language_code: str):
        """Load a specific language model into cache."""
        if language_code in self.models:
            return  # Already loaded
        
        model_path = self.model_paths.get(language_code)
        if not model_path or not os.path.exists(model_path):
            logger.warning(f"Model not found for language: {language_code} at {model_path}")
            return
        
        try:
            logger.info(f"Loading TTS model for {language_code} from {model_path}...")
            tokenizer = AutoTokenizer.from_pretrained(model_path)
            model = VitsModel.from_pretrained(model_path)
            model.eval()
            
            # Move to device
            if self.device != "cpu":
                model = model.to(self.device)
            
            self.tokenizers[language_code] = tokenizer
            self.models[language_code] = model
            
            logger.info(f"✓ {language_code.upper()} TTS model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load {language_code} TTS model: {e}")

    async def synthesize_speech(self, text: str, language_code: str = "en") -> str:
        """Synthesizes speech from text and saves to a file.
        
        Args:
            text: Text to synthesize
            language_code: Language code (en, hi, kn/kan)
        
        Returns:
            Path to generated audio file or empty string on error
        """
        # Normalize language code
        lang = language_code.lower()
        if lang not in self.model_paths:
            logger.warning(f"Unsupported language: {lang}, defaulting to English")
            lang = "en"
        
        # Load model if not already loaded
        if lang not in self.models:
            self._load_model(lang)
        
        # Check if model loaded successfully
        if lang not in self.models:
            logger.error(f"Failed to load model for {lang}")
            return ""
        
        try:
            # Get model and tokenizer for this language
            model = self.models[lang]
            tokenizer = self.tokenizers[lang]
            
            # Tokenize input
            inputs = tokenizer(text, return_tensors="pt")
            
            # Move to device
            if self.device != "cpu":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate speech
            with torch.no_grad():
                output = model(**inputs).waveform
            
            # Convert to numpy
            waveform = output.cpu().numpy()[0]
            
            # Get sampling rate
            sampling_rate = model.config.sampling_rate
            
            # Normalize audio to prevent distortion
            if waveform.max() > 0:
                waveform = waveform / np.abs(waveform).max() * 0.95
            
            # Convert to 16-bit PCM format
            waveform_int = np.int16(waveform * 32767)
            
            # Create filename with language code
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()
            filename = f"speech_{lang}_{text_hash}.wav"
            filepath = os.path.join(self.output_dir, filename)
            
            # Save as WAV
            scipy.io.wavfile.write(filepath, sampling_rate, waveform_int)
            
            logger.info(f"✓ Audio generated: {filename} ({lang.upper()})")
            
            # Return relative path for frontend
            return f"/audio/{filename}"
        
        except Exception as e:
            logger.error(f"Error synthesizing speech for {lang}: {e}")
            return ""


# Global TTS service instance
tts_service = TTSService()
