import logging
import json
import ollama
from typing import Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("drishtikosh")

class LLMService:
    """Service for interacting with local Llama 3 via Ollama."""
    
    def __init__(self):
        self.model_name = "llama3:8b"
        self.enabled = True
        logger.info(f"LLM Service initialized with {self.model_name} (Ollama)")

    def _build_system_prompt(self, task_type: str, context: Optional[str] = None) -> str:
        """Builds the system prompt based on the task type."""
        base_prompt = "You are an AI assistant for Drishtikosh, a learning platform for people with disabilities."
        
        if task_type == "explanation":
            prompt = f"{base_prompt} You are explaining a concept to a student with ADHD. Keep it engaging, use analogies, and break it down into simple steps. Use minimal emojis (max 1-2 per paragraph)."
        elif task_type == "quiz":
            prompt = f"{base_prompt} You are generating a quiz. Output ONLY valid JSON."
        elif task_type == "image_prompt":
            prompt = f"{base_prompt} You are generating a prompt for an image generator. Output ONLY the prompt text."
        else:
            prompt = base_prompt

        if context:
            prompt += f"\n\nContext:\n{context}"
            
        return prompt

    async def generate_content(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """Generates content using Ollama."""
        if not self.enabled:
            return "LLM Service is disabled."

        try:
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            
            messages.append({"role": "user", "content": prompt})

            response = ollama.chat(model=self.model_name, messages=messages)
            return response['message']['content']

        except Exception as e:
            logger.error(f"Error generating content with Ollama: {e}")
            return "I'm sorry, I couldn't generate a response at this time."

    async def generate_explanation(self, topic: str, mode: str = "adhd", context: Optional[str] = None) -> str:
        """Generates an explanation for a topic."""
        system_prompt = self._build_system_prompt("explanation", context)
        user_prompt = f"Explain '{topic}' for a student with {mode}. Keep it under 200 words."
        return await self.generate_content(user_prompt, system_instruction=system_prompt)

    async def generate_quiz(self, topic: str, explanation_text: str, num_questions: int = 1) -> Dict[str, Any]:
        """Generates a quiz based on the topic and explanation."""
        system_prompt = self._build_system_prompt("quiz")
        user_prompt = f"""
        Generate {num_questions} multiple-choice question(s) about '{topic}' based on this explanation:
        "{explanation_text}"

        Output strictly valid JSON in this format:
        {{
            "questions": [
                {{
                    "question": "Question text?",
                    "options": {{
                        "A": "Option A",
                        "B": "Option B",
                        "C": "Option C",
                        "D": "Option D"
                    }},
                    "correct_option": "A",
                    "explanation": "Why A is correct."
                }}
            ]
        }}
        """
        response_text = await self.generate_content(user_prompt, system_instruction=system_prompt)
        
        # Clean up JSON response if needed (Ollama sometimes adds markdown blocks)
        response_text = response_text.replace("```json", "").replace("```", "").strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse quiz JSON: {response_text}")
            return {"questions": []}

    async def generate_image_prompt(self, topic: str, mode: str = "adhd") -> str:
        """Generates a prompt for image generation."""
        system_prompt = self._build_system_prompt("image_prompt")
        user_prompt = f"Create a detailed, visual description of '{topic}' suitable for an educational illustration for {mode}. Keep it under 50 words."
        return await self.generate_content(user_prompt, system_instruction=system_prompt)


# Create singleton instance
llm_service = LLMService()
