"""
Memori client integration using MongoDB as backend.
Manages user memory including facts, interactions, and resources.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from app.db.mongo import get_db
from app.core.logging_config import logger


class MemoriClient:
    """
    Memori wrapper for managing user memory.
    Uses MongoDB as the storage backend.
    """
    
    def __init__(self):
        self.current_user_id: Optional[str] = None
        self.current_session_id: Optional[str] = None
    
    def set_scope(self, user_id: str, session_id: str):
        """Set the current user and session scope."""
        self.current_user_id = user_id
        self.current_session_id = session_id
        logger.debug(f"Memori scope set: user={user_id}, session={session_id}")
    
    async def store_fact(self, key: str, value: Any):
        """
        Store a long-term fact about the user.
        Facts are profile-level information (mode, grade, interests, etc.)
        """
        db = get_db()
        
        if not self.current_user_id:
            raise ValueError("User scope not set. Call set_scope first.")
        
        # Store as part of user document
        await db.users.update_one(
            {"_id": self.current_user_id},
            {"$set": {f"memori_facts.{key}": value}}
        )
        logger.debug(f"Stored fact: {key}={value}")
    
    async def store_interaction(self, role: str, content: str, metadata: Optional[Dict] = None):
        """
        Store a session interaction (user/assistant message).
        Part of the 4-day rolling window.
        """
        db = get_db()
        
        if not self.current_session_id:
            raise ValueError("Session scope not set. Call set_scope first.")
        
        interaction = {
            "session_id": self.current_session_id,
            "user_id": self.current_user_id,
            "role": role,  # "user" or "assistant"
            "content": content,
            "metadata": metadata or {},
            "created_at": datetime.utcnow()
        }
        
        # Store in a dedicated interactions collection
        await db.interactions.insert_one(interaction)
        logger.debug(f"Stored interaction: {role} - {content[:50]}...")
    
    async def store_resource(
        self, 
        resource_type: str, 
        topic: str, 
        content: Any, 
        meta: Optional[Dict] = None
    ):
        """
        Store a resource (explanation, video, quiz, etc.).
        """
        db = get_db()
        
        if not self.current_session_id:
            raise ValueError("Session scope not set. Call set_scope first.")
        
        resource = {
            "user_id": self.current_user_id,
            "session_id": self.current_session_id,
            "type": resource_type,
            "topic": topic,
            "content": content,
            "meta": meta or {},
            "created_at": datetime.utcnow()
        }
        
        result = await db.resources.insert_one(resource)
        logger.debug(f"Stored resource: {resource_type} - {topic}")
        return str(result.inserted_id)
    
    async def get_user_facts(self, user_id: str) -> Dict[str, Any]:
        """Get all stored facts for a user."""
        db = get_db()
        
        user = await db.users.find_one({"_id": user_id})
        if not user:
            return {}
        
        return user.get("memori_facts", {})
    
    async def get_recent_interactions(
        self, 
        user_id: str, 
        session_id: Optional[str] = None,
        last_days: int = 4
    ) -> List[Dict]:
        """
        Get recent interactions within the time window.
        If session_id is provided, filter by session.
        """
        db = get_db()
        
        cutoff_time = datetime.utcnow() - timedelta(days=last_days)
        
        query = {
            "user_id": user_id,
            "created_at": {"$gte": cutoff_time}
        }
        
        if session_id:
            query["session_id"] = session_id
        
        cursor = db.interactions.find(query).sort("created_at", 1)
        interactions = await cursor.to_list(length=100)
        
        logger.debug(f"Retrieved {len(interactions)} recent interactions")
        return interactions
    
    async def get_recent_resources(
        self, 
        user_id: str, 
        session_id: Optional[str] = None,
        last_days: int = 4
    ) -> List[Dict]:
        """Get recent resources within the time window."""
        db = get_db()
        
        cutoff_time = datetime.utcnow() - timedelta(days=last_days)
        
        query = {
            "user_id": user_id,
            "created_at": {"$gte": cutoff_time}
        }
        
        if session_id:
            query["session_id"] = session_id
        
        cursor = db.resources.find(query).sort("created_at", -1)
        resources = await cursor.to_list(length=50)
        
        logger.debug(f"Retrieved {len(resources)} recent resources")
        return resources


# Global Memori client instance
memori_client = MemoriClient()
