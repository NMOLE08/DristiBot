"""
Memory service: High-level interface for Memori operations.
Provides context building and memory management for AI interactions.
"""

from typing import Dict, List
from app.db.memori_client import memori_client
from app.db.mongo import get_db
from app.core.logging_config import logger
from bson import ObjectId


class MemoryService:
    """Service for managing user memory and context."""
    
    def __init__(self):
        self.memori = memori_client
    
    def set_scope(self, user_id: str, session_id: str):
        """Set the current user and session scope for memory operations."""
        self.memori.set_scope(user_id, session_id)
    
    async def store_interaction(self, role: str, content: str, metadata: Dict = None):
        """Store a user or assistant interaction in memory."""
        await self.memori.store_interaction(role, content, metadata)
    
    async def store_resource(self, resource_type: str, topic: str, content: any, meta: Dict = None):
        """Store a learning resource in memory."""
        return await self.memori.store_resource(resource_type, topic, content, meta)
    
    async def get_profile_context(self, user_id: str) -> str:
        """
        Build a formatted profile context string for the user.
        
        Args:
            user_id: The user's ID
            
        Returns:
            Formatted multi-line string with user profile information
        """
        db = get_db()
        
        # Get user document
        try:
            user = await db.users.find_one({"_id": ObjectId(user_id)})
        except:
            user = await db.users.find_one({"_id": user_id})
        
        if not user:
            return "USER PROFILE: Not found"
        
        # Get memori facts
        facts = await self.memori.get_user_facts(user_id)
        
        # Build context string
        context_lines = [
            "=" * 50,
            "USER PROFILE",
            "=" * 50,
            f"MODE: {user.get('mode', 'unknown').upper()}",
            f"PREFERRED LANGUAGE: {user.get('preferred_language', 'en').upper()}",
            f"INTEREST FIELD: {user.get('interest_field', 'general').title()}",
            f"NAME: {user.get('name', 'Student')}",
        ]
        
        # Add accessibility preferences
        prefs = user.get('accessibility_prefs', {})
        if prefs:
            context_lines.append("\nACCESSIBILITY PREFERENCES:")
            for key, value in prefs.items():
                context_lines.append(f"  - {key}: {value}")
        
        # Add custom facts if any
        if facts:
            context_lines.append("\nADDITIONAL CONTEXT:")
            for key, value in facts.items():
                context_lines.append(f"  - {key}: {value}")
        
        context_lines.append("=" * 50)
        
        return "\n".join(context_lines)
    
    async def get_session_context(self, user_id: str, session_id: str, last_days: int = 4) -> str:
        """
        Build a formatted session context string with recent interactions and resources.
        
        Args:
            user_id: The user's ID
            session_id: The current session ID
            last_days: Number of days to look back (default 4)
            
        Returns:
            Formatted multi-line string with session history
        """
        
        # Get recent interactions
        interactions = await self.memori.get_recent_interactions(
            user_id, 
            session_id=session_id,
            last_days=last_days
        )
        
        # Get recent resources
        resources = await self.memori.get_recent_resources(
            user_id,
            session_id=session_id,
            last_days=last_days
        )
        
        # Build context string
        context_lines = [
            "=" * 50,
            f"SESSION HISTORY (Last {last_days} days)",
            "=" * 50,
        ]
        
        if not interactions and not resources:
            context_lines.append("No previous interactions in this session.")
        else:
            # Add interactions
            if interactions:
                context_lines.append("\nRECENT CONVERSATION:")
                for interaction in interactions[-10:]:  # Last 10 interactions
                    role = interaction.get('role', 'unknown').upper()
                    content = interaction.get('content', '')
                    # Truncate long content
                    if len(content) > 150:
                        content = content[:150] + "..."
                    context_lines.append(f"{role}: {content}")
            
            # Add resources
            if resources:
                context_lines.append("\nRECENT RESOURCES:")
                for resource in resources[:5]:  # Last 5 resources
                    res_type = resource.get('type', 'unknown')
                    topic = resource.get('topic', 'N/A')
                    context_lines.append(f"  - {res_type.upper()}: {topic}")
        
        context_lines.append("=" * 50)
        
        return "\n".join(context_lines)
    
    async def summarize_session(self, user_id: str, session_id: str) -> Dict:
        """
        Get a summary of the current session.
        
        Args:
            user_id: The user's ID
            session_id: The session ID
            
        Returns:
            Dictionary with session summary data
        """
        
        interactions = await self.memori.get_recent_interactions(user_id, session_id)
        resources = await self.memori.get_recent_resources(user_id, session_id)
        
        # Count by type
        resource_counts = {}
        for res in resources:
            res_type = res.get('type', 'unknown')
            resource_counts[res_type] = resource_counts.get(res_type, 0) + 1
        
        return {
            "total_interactions": len(interactions),
            "total_resources": len(resources),
            "resource_breakdown": resource_counts,
            "topics_covered": list(set(r.get('topic') for r in resources if r.get('topic')))
        }


# Global memory service instance
memory_service = MemoryService()
