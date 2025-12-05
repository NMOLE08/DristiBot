"""
User management routes.
"""

from fastapi import APIRouter, HTTPException, status
from bson import ObjectId

from app.schemas.user_schemas import UserResponse, UserUpdateRequest
from app.db.mongo import get_db
from app.core.logging_config import logger

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """Get user profile."""
    db = get_db()
    
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        user = await db.users.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        name=user["name"],
        mode=user["mode"],
        preferred_language=user["preferred_language"],
        interest_field=user["interest_field"],
        accessibility_prefs=user.get("accessibility_prefs", {}),
        created_at=user["created_at"]
    )


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, update_data: UserUpdateRequest):
    """Update user preferences."""
    db = get_db()
    
    # Build update document
    update_doc = {}
    if update_data.name is not None:
        update_doc["name"] = update_data.name
    if update_data.mode is not None:
        update_doc["mode"] = update_data.mode
    if update_data.preferred_language is not None:
        update_doc["preferred_language"] = update_data.preferred_language
    if update_data.interest_field is not None:
        update_doc["interest_field"] = update_data.interest_field
    if update_data.accessibility_prefs is not None:
        update_doc["accessibility_prefs"] = update_data.accessibility_prefs
    
    if not update_doc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid fields to update"
        )
    
    # Update user
    try:
        result = await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_doc}
        )
    except:
        result = await db.users.update_one(
            {"_id": user_id},
            {"$set": update_doc}
        )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    logger.info(f"User {user_id} updated: {list(update_doc.keys())}")
    
    # Return updated user
    return await get_user(user_id)
