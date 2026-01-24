"""
API endpoints for authentication (simple username/password login with auto-registration).
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
import uuid
import logging

from app.core.database import get_database
from app.domain.models import User

logger = logging.getLogger(__name__)

router = APIRouter()


class LoginRequest(BaseModel):
    """Request model for login"""
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    """Response model for login"""
    user_id: str
    username: str
    is_new_user: bool


class ValidateResponse(BaseModel):
    """Response model for validation"""
    valid: bool
    username: str = ""


@router.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login or auto-register a user
    
    - If username exists: Return existing user (password is stored but not validated per PRD)
    - If username doesn't exist: Create new user with provided username and password
    """
    db = get_database()
    
    # Strip whitespace from username
    username = request.username.strip()
    password = request.password
    
    if not username:
        raise HTTPException(status_code=400, detail="Username cannot be empty")
    
    if not password:
        raise HTTPException(status_code=400, detail="Password cannot be empty")
    
    try:
        # Check if username exists
        existing_user = await db.users.find_one({"username": username})
        
        if existing_user:
            # User exists - return existing user (no password validation per PRD)
            logger.info(f"User logged in: {username}")
            return LoginResponse(
                user_id=existing_user["user_id"],
                username=existing_user["username"],
                is_new_user=False
            )
        
        # User doesn't exist - create new user
        user_id = str(uuid.uuid4())
        now = datetime.utcnow()
        
        new_user = User(
            user_id=user_id,
            username=username,
            password=password,  # Plain text per PRD
            fitness_preferences={},
            sport_profile=None,
            exploration_rate=50.0,
            total_points=0,
            created_at=now,
            updated_at=None,
            daily_free_clue_claims={}
        )
        
        # Insert new user
        user_dict = new_user.model_dump(mode='python')
        await db.users.insert_one(user_dict)
        
        # Create unique index on username if it doesn't exist
        # This is idempotent - won't fail if index already exists
        await db.users.create_index("username", unique=True)
        
        logger.info(f"New user created: {username} (user_id: {user_id})")
        
        return LoginResponse(
            user_id=user_id,
            username=username,
            is_new_user=True
        )
        
    except Exception as e:
        # Check for duplicate key error (race condition on username)
        if "duplicate key" in str(e).lower() or "E11000" in str(e):
            # Username was created by another request, try to fetch it
            existing_user = await db.users.find_one({"username": username})
            if existing_user:
                return LoginResponse(
                    user_id=existing_user["user_id"],
                    username=existing_user["username"],
                    is_new_user=False
                )
        
        logger.error(f"Login failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Login failed. Please try again."
        )


@router.get("/auth/validate/{user_id}")
async def validate_user(user_id: str):
    """Validate if a user_id is valid
    
    Returns:
        - valid: true with username if user exists
        - valid: false if user doesn't exist (returns 200, not 404)
    """
    db = get_database()
    
    try:
        user = await db.users.find_one({"user_id": user_id})
        
        if user:
            return ValidateResponse(
                valid=True,
                username=user.get("username", "")
            )
        
        return ValidateResponse(
            valid=False,
            username=""
        )
        
    except Exception as e:
        logger.error(f"Validation failed: {str(e)}", exc_info=True)
        return ValidateResponse(
            valid=False,
            username=""
        )
