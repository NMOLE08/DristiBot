"""
Intent detection utilities for understanding user commands.
Helps determine what action the user wants to take.
"""

from typing import Literal, Optional
import re


def detect_intent(user_text: str) -> Literal[
    "new_session",
    "end_session", 
    "summarize_session",
    "ask_question",
    "request_quiz",
    "request_video_explanation",
    "request_image",
    "unclear"
]:
    """
    Detect the user's intent from their input text.
    
    Args:
        user_text: The user's input message
        
    Returns:
        The detected intent type
    """
    
    text_lower = user_text.lower().strip()
    
    # New session indicators
    new_session_patterns = [
        r"\b(start|begin|new|create)\s+(session|learning)",
        r"\blet'?s\s+start\b",
        r"\bstart\s+learning\b"
    ]
    
    for pattern in new_session_patterns:
        if re.search(pattern, text_lower):
            return "new_session"
    
    # End session indicators
    end_session_patterns = [
        r"\b(end|stop|finish|close)\s+(session|learning)",
        r"\bi'?m\s+done\b",
        r"\bthat'?s\s+all\b"
    ]
    
    for pattern in end_session_patterns:
        if re.search(pattern, text_lower):
            return "end_session"
    
    # summarize session
    summarize_patterns = [
        r"\b(summarize|recap|review|what.*(learned|covered))\b",
        r"\bsummary\s+of\s+(session|today)",
    ]
    
    for pattern in summarize_patterns:
        if re.search(pattern, text_lower):
            return "summarize_session"
    
    # Quiz request
    quiz_patterns = [
        r"\b(quiz|test|questions|assess|check.*(understanding|knowledge))\b",
        r"\btest\s+me\b"
    ]
    
    for pattern in quiz_patterns:
        if re.search(pattern, text_lower):
            return "request_quiz"
    
    # Video explanation
    video_patterns = [
        r"\b(youtube|video|watch)\b",
        r"\bexplain\s+(this|the)\s+video\b",
        r"https?://.*youtube"
    ]
    
    for pattern in video_patterns:
        if re.search(pattern, text_lower):
            return "request_video_explanation"
    
    # Image/diagram request
    image_patterns = [
        r"\b(image|diagram|picture|illustration|visual|draw|show me)\b",
        r"\bcan\s+you\s+show\b"
    ]
    
    for pattern in image_patterns:
        if re.search(pattern, text_lower):
            return "request_image"
    
    # Default to asking a question if it seems like a question
    if "?" in text_lower or text_lower.startswith(("what", "why", "how", "when", "where", "who", "explain", "tell")):
        return "ask_question"
    
    # If unclear
    if len(text_lower) < 3:
        return "unclear"
    
    # Default to question
    return "ask_question"


def extract_topic(user_text: str) -> Optional[str]:
    """
    Extract the main topic from user's input.
    This is a simple implementation - can be enhanced with NLP.
    
    Args:
        user_text: The user's input message
        
    Returns:
        Extracted topic string or None
    """
    
    # Remove common question words
    topic = user_text.lower()
    remove_words = [
        "what is", "what are", "explain", "tell me about", 
        "how does", "how do", "can you", "please", "?"
    ]
    
    for phrase in remove_words:
        topic = topic.replace(phrase, "")
    
    topic = topic.strip()
    
    if len(topic) < 3 or len(topic) > 100:
        return None
    
    return topic
