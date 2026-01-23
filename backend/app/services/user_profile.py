"""
User profile service for managing sport profiles and exploration rates.
"""
from typing import Dict, Optional
from datetime import datetime
from fastapi import HTTPException
import logging

from app.core.database import get_database

logger = logging.getLogger(__name__)


class UserProfileService:
    """Service for managing user sport profiles"""
    
    def validate_profile(
        self, 
        sport_profile: Optional[str], 
        exploration_rate: Optional[float]
    ) -> None:
        """Validate profile data
        
        Raises:
            ValueError: If validation fails
        """
        if sport_profile is not None:
            # Trim whitespace
            sport_profile = sport_profile.strip()
            
            # Check length
            if len(sport_profile) > 400:
                raise ValueError("Sport profile description must be 400 characters or less")
            
            # Empty string is treated as None (clearing profile)
            if not sport_profile:
                sport_profile = None
        
        if exploration_rate is not None:
            if not isinstance(exploration_rate, (int, float)):
                raise ValueError("Exploration rate must be a number")
            if exploration_rate < 0.0 or exploration_rate > 100.0:
                raise ValueError("Exploration rate must be between 0.0 and 100.0")
    
    async def get_profile(self, user_id: str) -> Dict:
        """Get user's sport profile and exploration rate
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with user_id, sport_profile, and exploration_rate
            
        Raises:
            HTTPException: If user not found
        """
        db = get_database()
        user_doc = await db.users.find_one({"user_id": user_id})
        
        if not user_doc:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get profile data with defaults
        sport_profile = user_doc.get("sport_profile")
        exploration_rate = user_doc.get("exploration_rate", 50.0)
        
        return {
            "user_id": user_id,
            "sport_profile": sport_profile,
            "exploration_rate": float(exploration_rate)
        }
    
    async def update_profile(
        self, 
        user_id: str, 
        sport_profile: Optional[str], 
        exploration_rate: Optional[float]
    ) -> Dict:
        """Update user's sport profile and/or exploration rate
        
        Args:
            user_id: User identifier
            sport_profile: Sport profile description (max 400 chars, optional)
            exploration_rate: Exploration rate (0-100, optional)
            
        Returns:
            Dictionary with updated profile data
            
        Raises:
            HTTPException: If user not found or validation fails
        """
        # Validate input
        try:
            self.validate_profile(sport_profile, exploration_rate)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
        db = get_database()
        
        # Check if user exists
        user_doc = await db.users.find_one({"user_id": user_id})
        if not user_doc:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Prepare update data
        update_data = {"updated_at": datetime.utcnow()}
        
        if sport_profile is not None:
            # Trim and handle empty string
            sport_profile = sport_profile.strip()
            if not sport_profile:
                sport_profile = None
            update_data["sport_profile"] = sport_profile
        
        if exploration_rate is not None:
            update_data["exploration_rate"] = float(exploration_rate)
        
        # Update user document
        result = await db.users.update_one(
            {"user_id": user_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Return updated profile
        updated_doc = await db.users.find_one({"user_id": user_id})
        return {
            "user_id": user_id,
            "sport_profile": updated_doc.get("sport_profile"),
            "exploration_rate": float(updated_doc.get("exploration_rate", 50.0))
        }
