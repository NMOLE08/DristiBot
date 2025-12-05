"""
MongoDB client and database initialization with seed data.
"""

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ServerSelectionTimeoutError
from datetime import datetime, timedelta
from typing import Optional
import asyncio

from app.core.config import settings
from app.core.logging_config import logger


class MongoDB:
    """MongoDB connection manager."""
    
    client: Optional[AsyncIOMotorClient] = None
    db = None


# Global MongoDB instance
mongodb = MongoDB()


async def connect_to_mongo():
    """Connect to MongoDB."""
    try:
        logger.info(f"Connecting to MongoDB at {settings.mongo_uri}")
        mongodb.client = AsyncIOMotorClient(
            settings.mongo_uri,
            serverSelectionTimeoutMS=5000
        )
        
        # Test connection
        await mongodb.client.admin.command('ping')
        
        mongodb.db = mongodb.client[settings.mongo_db_name]
        logger.info(f"Successfully connected to MongoDB database: {settings.mongo_db_name}")
        
    except ServerSelectionTimeoutError as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close MongoDB connection."""
    if mongodb.client:
        mongodb.client.close()
        logger.info("MongoDB connection closed")


def get_db():
    """Get database instance."""
    return mongodb.db


async def init_db():
    """Initialize database: create collections and indexes."""
    db = get_db()
    
    # Create collections if they don't exist
    existing_collections = await db.list_collection_names()
    
    collections_to_create = ["users", "sessions", "resources", "quiz_attempts"]
    
    for collection_name in collections_to_create:
        if collection_name not in existing_collections:
            await db.create_collection(collection_name)
            logger.info(f"Created collection: {collection_name}")
    
    # Create indexes
    await db.users.create_index("email", unique=True)
    await db.sessions.create_index([("user_id", 1), ("created_at", -1)])
    await db.resources.create_index([("user_id", 1), ("session_id", 1), ("created_at", -1)])
    await db.quiz_attempts.create_index([("user_id", 1), ("created_at", -1)])
    
    logger.info("Database indexes created")


async def seed_dummy_data():
    """Insert dummy seed data if collections are empty."""
    db = get_db()
    
    # Check if users collection is empty
    user_count = await db.users.count_documents({})
    
    if user_count > 0:
        logger.info("Database already has data, skipping seed")
        return
    
    logger.info("Seeding dummy data...")
    
    # Create dummy users
    dummy_users = [
        {
            "email": "blind_user@drishtikosh.com",
            "name": "Rajesh Kumar",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5RA7u0Wgc7I8i",  # password: demo123
            "mode": "blind",
            "preferred_language": "hi",
            "interest_field": "cricket",
            "accessibility_prefs": {
                "short_answers": True,
                "slow_tts": True
            },
            "created_at": datetime.utcnow()
        },
        {
            "email": "adhd_user@drishtikosh.com",
            "name": "Priya Sharma",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5RA7u0Wgc7I8i",  # password: demo123
            "mode": "adhd",
            "preferred_language": "en",
            "interest_field": "football",
            "accessibility_prefs": {
                "short_answers": True,
                "gamified": True
            },
            "created_at": datetime.utcnow()
        },
        {
            "email": "deaf_user@drishtikosh.com",
            "name": "Arun Mehta",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5RA7u0Wgc7I8i",  # password: demo123
            "mode": "deaf",
            "preferred_language": "en",
            "interest_field": "space",
            "accessibility_prefs": {
                "visual_aids": True,
                "detailed_text": True
            },
            "created_at": datetime.utcnow()
        }
    ]
    
    result = await db.users.insert_many(dummy_users)
    user_ids = result.inserted_ids
    logger.info(f"Created {len(user_ids)} dummy users")
    
    # Create active sessions for each user
    dummy_sessions = []
    for i, user_id in enumerate(user_ids):
        session = {
            "user_id": str(user_id),
            "mode": dummy_users[i]["mode"],
            "created_at": datetime.utcnow(),
            "last_activity_at": datetime.utcnow(),
            "status": "active"
        }
        dummy_sessions.append(session)
    
    result = await db.sessions.insert_many(dummy_sessions)
    session_ids = result.inserted_ids
    logger.info(f"Created {len(session_ids)} dummy sessions")
    
    # Create dummy resources
    dummy_resources = [
        {
            "user_id": str(user_ids[1]),  # ADHD user
            "session_id": str(session_ids[1]),
            "type": "explanation",
            "topic": "photosynthesis",
            "content": "Photosynthesis is like a football game where plants are the players...",
            "meta": {
                "language": "en",
                "interest_field": "football"
            },
            "created_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "user_id": str(user_ids[2]),  # Deaf user
            "session_id": str(session_ids[2]),
            "type": "quiz",
            "topic": "Newton's Laws",
            "content": {
                "questions": [
                    {
                        "question": "What is Newton's First Law?",
                        "options": ["A", "B", "C", "D"],
                        "correct": "A",
                        "explanation": "..."
                    }
                ]
            },
            "meta": {
                "difficulty": "medium",
                "num_questions": 5
            },
            "created_at": datetime.utcnow() - timedelta(hours=3)
        }
    ]
    
    await db.resources.insert_many(dummy_resources)
    logger.info(f"Created {len(dummy_resources)} dummy resources")
    
    logger.info("Dummy data seeding completed successfully!")
