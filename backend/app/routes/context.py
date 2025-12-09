"""
Context file upload route.
Allows users to upload supplementary learning materials.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
from datetime import datetime
from bson import ObjectId

from app.db.mongo import get_db
from app.core.logging_config import logger

router = APIRouter(prefix="/context", tags=["Context"])


@router.post("/upload")
async def upload_context_file(
    user_id: str = Form(...),
    session_id: str = Form(...),
    file: UploadFile = File(...),
    description: Optional[str] = Form(None)
):
    """
    Upload a context file (PDF, text, etc.) for a learning session.
    
    Note: This is a simplified implementation. Full implementation would:
    - Store files in cloud storage (GCS, S3)
    - Extract text content from PDFs
    - Index content for retrieval
    """
    
    db = get_db()
    
    # Verify user and session
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        user = await db.users.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        session = await db.sessions.find_one({"_id": ObjectId(session_id)})
    except:
        session = await db.sessions.find_one({"_id": session_id})
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Read file content
    content = await file.read()
    
    logger.info(f"Context file uploaded: {file.filename} ({len(content)} bytes)")
    
    # Try to decode content as text
    text_content = None
    try:
        text_content = content.decode('utf-8')
    except:
        # If binary/PDF, we would need a parser. For now, just store description.
        logger.warning(f"Could not decode file {file.filename} as text")
    
    # Store metadata and content in database
    context_doc = {
        "user_id": user_id,
        "session_id": session_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(content),
        "description": description,
        "text_content": text_content,  # Store the actual text
        "uploaded_at": datetime.utcnow(),
        # In production, would store actual file URL here
        "file_url": f"/storage/context/{user_id}/{file.filename}"
    }
    
    result = await db.context_files.insert_one(context_doc)
    
    return {
        "message": "File uploaded successfully",
        "file_id": str(result.inserted_id),
        "filename": file.filename,
        "note": "Full file storage implementation pending"
    }


@router.get("/list/{session_id}")
async def list_context_files(session_id: str):
    """List all context files for a session."""
    
    db = get_db()
    
    cursor = db.context_files.find({"session_id": session_id})
    files = await cursor.to_list(length=100)
    
    return {
        "session_id": session_id,
        "files": [
            {
                "file_id": str(f["_id"]),
                "filename": f["filename"],
                "description": f.get("description"),
                "uploaded_at": f["uploaded_at"]
            }
            for f in files
        ]
    }
