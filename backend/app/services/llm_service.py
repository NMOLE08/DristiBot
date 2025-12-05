"""
LLM Service: Gemini 1.5 Pro integration via Vertex AI.
Handles AI-powered responses with memory awareness.
"""

from typing import Optional, Literal
import json

from app.core.config import settings
from app.core.logging_config import logger
from app.services.memory_service import memory_service
from app.utils import prompts

# Try to import Vertex AI - make it optional for development/testing
try:
    import vertexai
    from vertexai.preview.generative_models import GenerativeModel, GenerationConfig
    VERTEXAI_AVAILABLE = True
    logger.info("Vertex AI imports successful")
except ImportError as e:
    VERTEXAI_AVAILABLE = False
    logger.warning(f"Vertex AI not available: {e}. LLM service will run in stub mode.")
    GenerativeModel = None
    GenerationConfig = None

# Initialize Vertex AI if available
if VERTEXAI_AVAILABLE:
    try:
        # Explicitly load credentials if available
        from google.oauth2 import service_account
        import os
        
        credentials = None
        if os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
            try:
                credentials = service_account.Credentials.from_service_account_file(
                    os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
                )
                logger.info("Loaded credentials from service account file")
            except Exception as e:
                logger.warning(f"Failed to load service account credentials: {e}")
        
        vertexai.init(
            project=settings.gcp_project_id,
            location=settings.gcp_location,
            credentials=credentials
        )
        logger.info("Vertex AI initialized successfully")
    except Exception as e:
        logger.warning(f"Failed to initialize Vertex AI: {e}. LLM service will run in stub mode.")
        VERTEXAI_AVAILABLE = False



class LLMService:
    """Service for interacting with Gemini 1.5 Pro via Vertex AI."""
    
    def __init__(self):
        self.model_name = "gemini-2.0-flash-exp"
        
        if VERTEXAI_AVAILABLE:
            try:
                self.model = GenerativeModel(self.model_name)
                self.enabled = True
                logger.info(f"LLM Service initialized with {self.model_name}")
            except Exception as e:
                logger.warning(f"Failed to create GenerativeModel: {e}. Running in stub mode.")
                self.model = None
                self.enabled = False
        else:
            self.model = None
            self.enabled = False
            logger.info("LLM Service running in STUB mode (Vertex AI not available)")
        
        # Default generation config
        if GenerationConfig:
            self.generation_config = GenerationConfig(
                temperature=0.7,
                top_p=0.95,
                top_k=40,
                max_output_tokens=2048,
            )
        else:
            self.generation_config = None
    
    async def call_gemini_with_memory(
        self,
        user_id: str,
        session_id: str,
        user_text: str,
        mode: Literal["blind", "adhd", "deaf"],
        language: str = "en",
        task_type: str = "explanation",
        **kwargs
    ) -> str:
        """
        Call Gemini with memory-aware context.
        
        Args:
            user_id: User's ID
            session_id: Current session ID
            user_text: User's input text
            mode: User's accessibility mode
            language: Preferred language
            task_type: Type of task (explanation, video, quiz, etc.)
            **kwargs: Additional parameters for prompt building
            
        Returns:
            AI-generated response text
        """
        
        # Set memory scope
        memory_service.set_scope(user_id, session_id)
        
        # Get context
        profile_ctx = await memory_service.get_profile_context(user_id)
        session_ctx = await memory_service.get_session_context(user_id, session_id)
        
        # Build system prompt based on task type
        system_prompt = self._build_system_prompt(
            mode=mode,
            language=language,
            task_type=task_type,
            profile_context=profile_ctx,
            session_context=session_ctx,
            user_text=user_text,
            **kwargs
        )
        
        logger.debug(f"Calling Gemini for task: {task_type}, mode: {mode}")
        
        # Store user interaction
        await memory_service.store_interaction("user", user_text)
        
        # If LLM not available, return a stub response
        if not self.enabled:
            stub_response = f"""[STUB MODE - Vertex AI not configured]

This is a placeholder response for: {user_text}

Task type: {task_type}
Mode: {mode}
Language: {language}

To enable real AI responses:
1. Set up Google Cloud Project
2. Enable Vertex AI API
3. Create service account and download JSON key
4. Update .env file with GCP_PROJECT_ID and GOOGLE_APPLICATION_CREDENTIALS
5. Restart the server

Profile: {profile_ctx[:200]}...
Session: {session_ctx[:200]}...
"""
            await memory_service.store_interaction("assistant", stub_response)
            return stub_response
        
        try:
            # Call Gemini
            response = self.model.generate_content(
                system_prompt,
                generation_config=self.generation_config
            )
            
            assistant_text = response.text
            
            # Store assistant interaction
            await memory_service.store_interaction("assistant", assistant_text)
            
            logger.info(f"Gemini response generated successfully ({len(assistant_text)} chars)")
            
            return assistant_text
            
        except Exception as e:
            logger.error(f"Error calling Gemini: {e}")
            return f"I apologize, but I encountered an error: {str(e)}"
    
    def _build_system_prompt(
        self,
        mode: str,
        language: str,
        task_type: str,
        profile_context: str,
        session_context: str,
        user_text: str,
        **kwargs
    ) -> str:
        """
        Build the appropriate system prompt based on task type.
        
        Args:
            mode: User's accessibility mode
            language: Preferred language
            task_type: Type of task
            profile_context: User profile context
            session_context: Session history context
            user_text: User's input text
            **kwargs: Additional task-specific parameters
            
        Returns:
            Formatted system prompt
        """
        
        if task_type == "explanation":
            topic = kwargs.get("topic", user_text)
            interest_field = kwargs.get("interest_field", "general")
            return prompts.build_explanation_prompt(
                mode=mode,
                language=language,
                topic=topic,
                interest_field=interest_field,
                profile_context=profile_context,
                session_context=session_context
            )
        
        elif task_type == "video_explanation":
            youtube_url = kwargs.get("youtube_url", "")
            focus_topic = kwargs.get("focus_topic", "")
            interest_field = kwargs.get("interest_field", "general")
            return prompts.build_video_explanation_prompt(
                mode=mode,
                language=language,
                youtube_url=youtube_url,
                focus_topic=focus_topic,
                interest_field=interest_field,
                profile_context=profile_context,
                session_context=session_context
            )
        
        elif task_type == "image":
            topic = kwargs.get("topic", user_text)
            description = kwargs.get("description", "")
            interest_field = kwargs.get("interest_field", "general")
            return prompts.build_image_prompt(
                mode=mode,
                language=language,
                topic=topic,
                description=description,
                interest_field=interest_field,
                profile_context=profile_context,
                session_context=session_context
            )
        
        elif task_type == "quiz":
            explanation_text = kwargs.get("explanation_text", "")
            topic = kwargs.get("topic", "")
            difficulty = kwargs.get("difficulty", "medium")
            num_questions = kwargs.get("num_questions", 5)
            interest_field = kwargs.get("interest_field", "general")
            return prompts.build_quiz_prompt(
                mode=mode,
                language=language,
                explanation_text=explanation_text,
                topic=topic,
                difficulty=difficulty,
                num_questions=num_questions,
                interest_field=interest_field,
                profile_context=profile_context,
                session_context=session_context
            )
        
        elif task_type == "blind_assistant":
            return prompts.build_blind_assistant_prompt(
                user_query=user_text,
                profile_context=profile_context,
                session_context=session_context
            )
        
        else:
            # Generic prompt
            return f"""{profile_context}

{session_context}

You are Drishtikosh, an AI learning assistant.

User mode: {mode}
Language: {language}

User query: {user_text}

Please provide a helpful, mode-appropriate response.
"""
    
    async def parse_quiz_response(self, quiz_text: str) -> dict:
        """
        Parse the quiz JSON from Gemini's response.
        
        Args:
            quiz_text: Raw text response containing quiz JSON
            
        Returns:
            Parsed quiz dictionary
        """
        try:
            # Extract JSON from markdown code blocks if present
            if "```json" in quiz_text:
                start = quiz_text.find("```json") + 7
                end = quiz_text.find("```", start)
                quiz_text = quiz_text[start:end].strip()
            elif "```" in quiz_text:
                start = quiz_text.find("```") + 3
                end = quiz_text.find("```", start)
                quiz_text = quiz_text[start:end].strip()
            
            quiz_data = json.loads(quiz_text)
            return quiz_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse quiz JSON: {e}")
            # Return a fallback structure
            return {
                "questions": []
            }


# Global LLM service instance
llm_service = LLMService()
