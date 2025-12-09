"""
Authentication routes: register and login.
"""

from fastapi import APIRouter, HTTPException, status, Request
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from bson import ObjectId
import json

from app.schemas.user_schemas import UserRegisterRequest, UserLoginRequest, UserResponse
from app.schemas.auth_schemas import TokenResponse
from app.db.mongo import get_db
from app.core.config import settings
from app.core.logging_config import logger

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(data: dict) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiration_minutes)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.jwt_secret, 
        algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


@router.post("/register", response_model=TokenResponse)
async def register(request: Request):
    """
    Register a new user.
    Supports both email and user_id (frontend style).
    """
    db = get_db()
    
    # Get raw JSON to avoid Pydantic validation issues with optional email
    user_data = await request.json()
    
    # Parse and validate manually
    user_id_val = user_data.get("user_id") or user_data.get("email")
    if not user_id_val:
        raise HTTPException(status_code=400, detail="Either email or user_id is required")
    
    name = user_data.get("name")
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")
    
    password = user_data.get("password")
    if not password:
        raise HTTPException(status_code=400, detail="Password is required")
    
    mode_val = user_data.get("mode") or user_data.get("perception")
    if not mode_val:
        raise HTTPException(status_code=400, detail="Mode/Perception is required")
    
    interest_val = user_data.get("interest_field") or user_data.get("vibe") or "general"
    preferred_lang = user_data.get("preferred_language", "en")
    email_val = user_data.get("email")
    
    # Check if user already exists (by email or user_id)
    query = {"$or": []}
    if email_val:
        query["$or"].append({"email": email_val})
    if user_data.get("user_id"):
        query["$or"].append({"user_id": user_data.get("user_id")})
    
    # If no specific fields, check generic user_id field in db
    if not query["$or"]:
        query = {"user_id": user_id_val}
        
    existing_user = await db.users.find_one(query)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User ID or Email already registered"
        )
    
    # Hash password
    password_hash = get_password_hash(password)
    
    # Create user document
    # Generate a unique email if none provided (to avoid duplicate key errors)
    if not email_val:
        email_val = f"{user_id_val}@drishtikosh.local"
    
    user_doc = {
        "user_id": user_id_val,  # Primary identifier
        "email": email_val,
        "name": name,
        "password_hash": password_hash,
        "mode": mode_val,
        "preferred_language": preferred_lang,
        "interest_field": interest_val,
        "accessibility_prefs": user_data.get("accessibility_prefs", {}),
        "created_at": datetime.utcnow(),
        "memori_facts": {}
    }
    
    # Insert into database
    result = await db.users.insert_one(user_doc)
    db_id = str(result.inserted_id)
    
    logger.info(f"New user registered: {user_id_val}")
    
    # Create access token
    access_token = create_access_token({
        "sub": db_id,
        "user_id": user_id_val,
        "mode": mode_val
    })
    
    return TokenResponse(
        access_token=access_token,
        user_id=db_id,
        mode=mode_val
    )


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLoginRequest):
    """
    Login user with user_id/email and password.
    """
    db = get_db()
    
    identifier = login_data.user_id or login_data.email
    if not identifier:
        raise HTTPException(status_code=400, detail="User ID or Email required")
    
    # Find user by user_id or email
    user = await db.users.find_one({
        "$or": [
            {"email": identifier},
            {"user_id": identifier}
        ]
    })
    
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = create_access_token({
        "sub": str(user["_id"]),
        "user_id": user.get("user_id", user.get("email")),
        "mode": user["mode"]
    })
    
    return TokenResponse(
        access_token=access_token,
        user_id=str(user["_id"]),
        mode=user["mode"]
    )
