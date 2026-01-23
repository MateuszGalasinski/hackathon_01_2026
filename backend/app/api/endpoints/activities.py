from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
from bson import ObjectId
import logging
import re

from app.core.database import get_database
from app.domain.models import ActivitySubmission, BingoCard, BingoSquare
from app.services.task_verification import MockedTaskVerificationService
from app.services.activity_history import ActivityHistoryService

logger = logging.getLogger(__name__)

router = APIRouter()
verification_service = MockedTaskVerificationService()
activity_history_service = ActivityHistoryService()

# Hardcoded user for now (matching bingo.py)
HARDCODED_USER_ID = "gym_bro_001"


class ActivitySubmissionRequest(BaseModel):
    description: str = Field(..., min_length=1, max_length=2000)
    
    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str):
        """Validate description: non-empty, max 300 words"""
        # Strip whitespace
        v = v.strip()
        if not v:
            raise ValueError("Activity description cannot be empty.")
        
        # Count words (split on whitespace)
        words = v.split()
        if len(words) > 300:
            raise ValueError("Activity description must be 300 words or less.")
        
        return v


async def get_current_month_bingo_card(user_id: str) -> BingoCard:
    """Get bingo card for current month"""
    db = get_database()
    
    # Get current month in YYYY-MM format
    now = datetime.utcnow()
    current_month = now.strftime("%Y-%m")
    
    # Find bingo card for current month
    card_doc = await db.bingo_cards.find_one({
        "user_id": user_id,
        "month": current_month
    })
    
    if not card_doc:
        raise HTTPException(
            status_code=404, 
            detail="No bingo card found for current month. Please generate a bingo card first."
        )
    
    # Convert MongoDB document to BingoCard
    squares = []
    for square_data in card_doc.get("squares", []):
        # Handle datetime conversion for completed_at if present
        if "completed_at" in square_data and square_data["completed_at"]:
            if isinstance(square_data["completed_at"], str):
                square_data["completed_at"] = datetime.fromisoformat(square_data["completed_at"])
        squares.append(BingoSquare(**square_data))
    
    created_at = card_doc.get("created_at")
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    elif created_at is None:
        created_at = datetime.utcnow()
    
    generated_at = card_doc.get("generated_at")
    if generated_at and isinstance(generated_at, str):
        generated_at = datetime.fromisoformat(generated_at)
    
    return BingoCard(
        card_id=str(card_doc["_id"]),
        user_id=card_doc["user_id"],
        month=card_doc["month"],
        squares=squares,
        total_points=card_doc.get("total_points", 0),
        summary=card_doc.get("summary"),
        created_at=created_at,
        generated_at=generated_at,
        generation_metadata=card_doc.get("generation_metadata")
    )


async def update_task_completion_and_points(
    user_id: str,
    bingo_card: BingoCard,
    completed_square_ids: list[int]
) -> int:
    """Update task completion status and calculate points
    
    Returns:
        Total points earned (only for newly completed tasks)
    """
    db = get_database()
    
    if not completed_square_ids:
        return 0
    
    # Convert card_id to ObjectId for MongoDB operations
    if not bingo_card.card_id:
        return 0
    
    try:
        card_object_id = ObjectId(bingo_card.card_id)
    except Exception:
        logger.error(f"Invalid card_id format: {bingo_card.card_id}")
        return 0
    
    # Get current card state
    card_doc = await db.bingo_cards.find_one({
        "_id": card_object_id,
        "user_id": user_id
    })
    
    if not card_doc:
        return 0
    
    points_earned = 0
    now = datetime.utcnow()
    
    # Update squares that are newly completed
    for square_id in completed_square_ids:
        # Find the square in the card
        square_index = None
        for i, square in enumerate(bingo_card.squares):
            if square.square_id == square_id:
                square_index = i
                break
        
        if square_index is None:
            continue
        
        square = bingo_card.squares[square_index]
        
        # Only update if not already completed
        if not square.is_completed:
            # Update square in database
            await db.bingo_cards.update_one(
                {"_id": card_object_id},
                {
                    "$set": {
                        f"squares.{square_index}.is_completed": True,
                        f"squares.{square_index}.completed_at": now
                    }
                }
            )
            points_earned += square.points
    
    # Update user's total points
    if points_earned > 0:
        # Update or create user document
        await db.users.update_one(
            {"user_id": user_id},
            {"$inc": {"total_points": points_earned}},
            upsert=True
        )
        
        # Also update bingo card total_points
        await db.bingo_cards.update_one(
            {"_id": card_object_id},
            {"$inc": {"total_points": points_earned}}
        )
    
    return points_earned


@router.post("/users/{user_id}/activities", response_model=ActivitySubmission)
async def submit_activity(user_id: str, request: ActivitySubmissionRequest):
    """Submit an activity description for task verification"""
    # For now, only support the hardcoded user
    if user_id != HARDCODED_USER_ID:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Get current month bingo card
        bingo_card = await get_current_month_bingo_card(user_id)
        
        # Verify activity against all tasks
        verification_results = await verification_service.verify_activity(
            request.description,
            bingo_card
        )
        
        # Filter out tasks that are already completed
        # Check which tasks are newly completed
        completed_square_ids = []
        for result in verification_results:
            if result.is_completed:
                # Check if task is already completed in bingo card
                square = next(
                    (s for s in bingo_card.squares if s.square_id == result.square_id),
                    None
                )
                if square and not square.is_completed:
                    completed_square_ids.append(result.square_id)
                elif square and square.is_completed:
                    # Task already completed - update feedback
                    result.is_completed = False
                    result.feedback = f"This task was already completed on {square.completed_at.strftime('%Y-%m-%d') if square.completed_at else 'previously'}."
                    result.precise_clue = None
        
        # Calculate points (only for newly completed tasks)
        points_earned = await update_task_completion_and_points(
            user_id,
            bingo_card,
            completed_square_ids
        )
        
        # Set activity date to current day (UTC, time set to 00:00:00)
        now = datetime.utcnow()
        activity_date = datetime(now.year, now.month, now.day)
        
        # Create activity submission
        activity = ActivitySubmission(
            user_id=user_id,
            description=request.description,
            activity_date=activity_date,
            submitted_at=datetime.utcnow(),
            completed_tasks=completed_square_ids,
            points_earned=points_earned,
            verification_results=verification_results
        )
        
        # Save activity to history
        activity = await activity_history_service.save_activity(activity)
        
        return activity
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Activity submission failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Activity submission failed. Please try again later."
        )


@router.get("/users/{user_id}/activities")
async def get_activity_history(
    user_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    month: Optional[str] = Query(default=None, pattern=r'^\d{4}-\d{2}$')
):
    """Get user's activity history"""
    # For now, only support the hardcoded user
    if user_id != HARDCODED_USER_ID:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        activities, total = await activity_history_service.get_user_activities(
            user_id=user_id,
            limit=limit,
            offset=offset,
            month=month
        )
        
        return {
            "activities": activities,
            "total": total,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Failed to retrieve activity history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve activity history. Please try again later."
        )
