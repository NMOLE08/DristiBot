"""
Image service for image generation using Vertex AI Imagen.
"""

import os
import base64
import hashlib
from typing import Optional
from datetime import datetime

from app.core.config import settings
from app.core.logging_config import logger

# Try to import Vertex AI Imagen
try:
    import vertexai
    from vertexai.preview.vision_models import ImageGenerationModel
    IMAGEN_AVAILABLE = True
    logger.info("Vertex AI Imagen imports successful")
except ImportError as e:
    IMAGEN_AVAILABLE = False
    logger.warning(f"Vertex AI Imagen not available: {e}. Image generation will be stubbed.")
    ImageGenerationModel = None


class ImageService:
    """Service for image generation and manipulation using Vertex AI Imagen."""
    
    def __init__(self):
        self.enabled = False
        self.model = None
        
        if IMAGEN_AVAILABLE:
            try:
                # Imagen model is already initialized via vertexai.init() in main.py
                self.model = ImageGenerationModel.from_pretrained(settings.imagen_model)
                self.enabled = True
                logger.info(f"Image Service initialized with Imagen model: {settings.imagen_model}")
            except Exception as e:
                logger.warning(f"Failed to initialize Imagen model: {e}. Running in stub mode.")
                self.enabled = False
        else:
            logger.info("Image Service running in STUB mode (Imagen not available)")
        
        # Ensure output directory exists
        os.makedirs(settings.generated_images_dir, exist_ok=True)
        for mode in ['adhd', 'deaf', 'blind']:
            os.makedirs(os.path.join(settings.generated_images_dir, mode), exist_ok=True)
    
    def _generate_filename(self, prompt: str, mode: str = "general") -> str:
        """Generate a unique filename based on prompt hash and timestamp."""
        # Create hash of prompt for uniqueness
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{mode}_{timestamp}_{prompt_hash}.png"
    
    async def generate_image(
        self, 
        prompt: str, 
        mode: str = "general",
        number_of_images: int = 1,
        guidance_scale: float = 15.0,
        seed: Optional[int] = None
    ) -> Optional[str]:
        """
        Generate an image from a text prompt using Vertex AI Imagen.
        
        Args:
            prompt: Text description of image to generate
            mode: User mode (adhd, deaf, blind) for organizing storage
            number_of_images: Number of images to generate (default 1)
            guidance_scale: How closely to follow the prompt (7-20, default 15)
            seed: Random seed for reproducibility
            
        Returns:
            Relative path to generated image, or None if generation fails
        """
        
        if not self.enabled:
            logger.warning("Image generation called but Imagen is not available (stub mode)")
            return None
        
        try:
            logger.info(f"Generating image with Imagen for mode '{mode}': {prompt[:100]}...")
            
            # Generate image using Imagen
            response = self.model.generate_images(
                prompt=prompt,
                number_of_images=number_of_images,
                guidance_scale=guidance_scale,
                seed=seed
            )
            
            if not response or not response.images:
                logger.error("Imagen returned no images")
                return None
            
            # Get the first generated image
            image = response.images[0]
            
            # Generate filename
            filename = self._generate_filename(prompt, mode)
            
            # Determine save path based on mode
            mode_dir = mode if mode in ['adhd', 'deaf', 'blind'] else 'general'
            save_dir = os.path.join(settings.generated_images_dir, mode_dir)
            save_path = os.path.join(save_dir, filename)
            
            # Save image to file
            image.save(location=save_path, include_generation_parameters=False)
            
            logger.info(f"Image generated and saved successfully: {save_path}")
            
            # Return relative path for API response
            relative_path = f"/generated_images/{mode_dir}/{filename}"
            return relative_path
            
        except Exception as e:
            logger.error(f"Error generating image with Imagen: {e}")
            return None
    
    def _sanitize_image_prompt(self, llm_prompt: str, topic: str, mode: str) -> str:
        """
        Sanitize LLM-generated prompt to avoid content policy violations.
        Extracts key visual concepts and reformats them in a safe way.
        """
        # Remove problematic phrases that trigger filters
        unsafe_words = [
            'create', 'generate', 'make', 'render', '3d', 'realistic', 
            'photorealistic', 'detailed', 'intricate', 'complex',
            'vibrant', 'dynamic', 'dramatic', 'intense'
        ]
        
        # Extract nouns and visual descriptors (simplified approach)
        words = llm_prompt.lower().split()
        
        # Keep educational safe words
        safe_keywords = []
        educational_terms = [
            'diagram', 'illustration', 'chart', 'graph', 'concept',
            'simple', 'clean', 'clear', 'bright', 'colorful',
            'educational', 'learning', 'teaching', 'study',
            'atom', 'cell', 'planet', 'star', 'molecule', 'force',
            'shape', 'color', 'line', 'circle', 'square', 'arrow'
        ]
        
        for word in words:
            # Remove punctuation
            clean_word = word.strip('.,!?;:\'"')
            if clean_word in educational_terms or len(clean_word) > 15:
                # Skip very long words (might be generated descriptions)
                continue
            if clean_word not in unsafe_words:
                safe_keywords.append(clean_word)
        
        # Build safe prompt from topic and mode
        topic_lower = topic.lower()
        
        # Determine subject category  
        if any(word in topic_lower for word in ['newton', 'physics', 'force', 'motion', 'energy']):
            base = "Simple physics diagram"
        elif any(word in topic_lower for word in ['math', 'equation', 'number', 'geometry']):
            base = "Simple mathematics illustration"
        elif any(word in topic_lower for word in ['chemistry', 'molecule', 'atom', 'element']):
            base = "Simple chemistry diagram"
        elif any(word in topic_lower for word in ['biology', 'cell', 'plant', 'animal', 'photosynthesis']):
            base = "Simple biology illustration"
        elif any(word in topic_lower for word in ['space', 'solar', 'planet', 'star', 'galaxy']):
            base = "Simple space diagram"
        elif any(word in topic_lower for word in ['computer', 'programming', 'code', 'algorithm']):
            base = "Simple computer science diagram"
        else:
            base = f"Simple educational diagram about {topic[:30]}"
        
        # Add mode-specific style
        if mode == "adhd":
            style = "bright colors, clear shapes, engaging"
        elif mode == "deaf":
            style = "clear labels, organized layout, professional"
        else:
            style = "high contrast, bold lines, simple"
        
        # Combine into safe prompt
        sanitized = f"{base}, {style}, educational style"
        
        logger.info(f"Sanitized prompt from {len(llm_prompt)} to {len(sanitized)} chars")
        logger.debug(f"Original: {llm_prompt[:100]}...")
        logger.debug(f"Sanitized: {sanitized}")
        
        return sanitized

    async def generate_educational_image(
        self,
        topic: str,
        description: str,
        mode: str,
        interest_field: Optional[str] = None
    ) -> Optional[str]:
        """
        Generate an educational image tailored to the learning mode.
        Uses LLM description but sanitizes it to avoid content policy issues.
        
        Args:
            topic: Main educational topic
            description: LLM-generated description/prompt
            mode: Learning mode (adhd, deaf, blind)
            interest_field: User's interest for context
            
        Returns:
            Relative path to generated image, or None
        """
        
        # Sanitize the LLM-generated prompt
        safe_prompt = self._sanitize_image_prompt(description, topic, mode)
        
        logger.info(f"Generating dynamic image for '{topic}' in {mode} mode")
        
        return await self.generate_image(
            prompt=safe_prompt,
            mode=mode,
            guidance_scale=12.0  # Lower guidance for better success rate
        )
    
    async def create_diagram(
        self, 
        diagram_description: str, 
        diagram_type: str = "flowchart",
        mode: str = "general"
    ) -> Optional[str]:
        """
        Create a diagram from description using Imagen.
        
        Args:
            diagram_description: Description of diagram
            diagram_type: Type (flowchart, mindmap, process, etc.)
            mode: Learning mode for tailoring
            
        Returns:
            Path to generated diagram
        """
        
        prompt = (
            f"Create a clear educational {diagram_type} diagram. "
            f"{diagram_description}. "
            f"Style: clean lines, labeled components, easy to read, professional educational diagram"
        )
        
        return await self.generate_image(
            prompt=prompt,
            mode=mode,
            guidance_scale=20.0  # Maximum guidance for diagram accuracy
        )


# Global image service instance
image_service = ImageService()
