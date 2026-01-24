from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import logging

from app.core.database import get_database
from app.services.user_profile import UserProfileService

logger = logging.getLogger(__name__)

router = APIRouter()
profile_service = UserProfileService()


class ProfileUpdateRequest(BaseModel):
    """Request model for profile update"""
    sport_profile: Optional[str] = Field(None, max_length=400)
    exploration_rate: Optional[float] = Field(None, ge=0.0, le=100.0)


@router.get("/users/{user_id}/profile")
async def get_profile(user_id: str):
    """Get user's sport profile and exploration rate"""
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        profile = await profile_service.get_profile(user_id)
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve profile. Please try again later."
        )


@router.put("/users/{user_id}/profile")
async def update_profile(user_id: str, request: ProfileUpdateRequest):
    """Update user's sport profile and/or exploration rate"""
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        profile = await profile_service.update_profile(
            user_id=user_id,
            sport_profile=request.sport_profile,
            exploration_rate=request.exploration_rate
        )
        return profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to update profile. Please try again later."
        )
