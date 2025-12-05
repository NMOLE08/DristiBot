"""
Session management routes.
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from bson import ObjectId

from app.schemas.session_schemas import SessionStartRequest, SessionResponse, SessionEndRequest
from app.db.mongo import get_db
from app.core.logging_config import logger

router = APIRouter(prefix="/session", tags=["Sessions"])


@router.post("/start", response_model=SessionResponse)
async def start_session(request: SessionStartRequest):
    """
    Start a new learning session for a user.
    """
    db = get_db()
    
    # Get user to determine mode
    try:
        user = await db.users.find_one({"_id": ObjectId(request.user_id)})
    except:
        user = await db.users.find_one({"_id": request.user_id})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create session
    session_doc = {
        "user_id": request.user_id,
        "mode": user["mode"],
        "created_at": datetime.utcnow(),
        "last_activity_at": datetime.utcnow(),
        "status": "active"
    }
    
    result = await db.sessions.insert_one(session_doc)
    session_id = str(result.inserted_id)
    
    logger.info(f"Session started: {session_id} for user {request.user_id}")
    
    return SessionResponse(
        id=session_id,
        user_id=request.user_id,
        mode=user["mode"],
        created_at=session_doc["created_at"],
        last_activity_at=session_doc["last_activity_at"],
        status="active"
    )


@router.post("/end", response_model=dict)
async def end_session(request: SessionEndRequest):
    """
    End an active learning session.
    """
    db = get_db()
    
    # Update session status
    try:
        result = await db.sessions.update_one(
            {"_id": ObjectId(request.session_id)},
            {"$set": {
                "status": "ended",
                "last_activity_at": datetime.utcnow()
            }}
        )
    except:
        result = await db.sessions.update_one(
            {"_id": request.session_id},
            {"$set": {
                "status": "ended",
                "last_activity_at": datetime.utcnow()
            }}
        )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    logger.info(f"Session ended: {request.session_id}")
    
    return {"message": "Session ended successfully", "session_id": request.session_id}


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """Get session details."""
    db = get_db()
    
    try:
        session = await db.sessions.find_one({"_id": ObjectId(session_id)})
    except:
        session = await db.sessions.find_one({"_id": session_id})
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return SessionResponse(
        id=str(session["_id"]),
        user_id=session["user_id"],
        mode=session["mode"],
        created_at=session["created_at"],
        last_activity_at=session["last_activity_at"],
        status=session["status"]
    )
