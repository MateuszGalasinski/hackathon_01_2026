"""
API endpoints for user journey summary feature.
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import logging

from app.core.database import get_database
from app.domain.models import BingoCard, BingoSquare, UserSummary, ExerciseTypeFrequency
from app.services.summary_generation import SummaryGenerationService, SummaryGenerationRequest
from app.services.user_profile import UserProfileService
from app.services.activity_history import ActivityHistoryService

logger = logging.getLogger(__name__)

router = APIRouter()
summary_service = SummaryGenerationService()
profile_service = UserProfileService()
activity_history_service = ActivityHistoryService()

# Hardcoded user for now (matching other endpoints)
HARDCODED_USER_ID = "gym_bro_001"


class SummaryResponse(BaseModel):
    """Response model for summary endpoint"""
    user_id: str
    title: str
    welcome_message: str
    journey_details: str
    new_activities: list[str]
    common_exercise_types: list[dict]
    fully_completed_bingo_cards_count: int
    completed_tasks_count: int
    generated_at: datetime
    needs_regeneration: bool


async def _get_all_bingo_cards(user_id: str) -> list[BingoCard]:
    """Get all bingo cards for a user"""
    db = get_database()
    
    # Get all bingo cards for the user
    cursor = db.bingo_cards.find({"user_id": user_id}).sort("month", -1)
    
    cards = []
    async for card_doc in cursor:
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
        
        card = BingoCard(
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
        cards.append(card)
    
    return cards


async def get_fully_completed_bingo_cards(user_id: str) -> list[BingoCard]:
    """Get all fully completed bingo cards for a user
    
    A fully completed bingo card is one where all squares with tasks are completed.
    """
    all_cards = await _get_all_bingo_cards(user_id)
    
    fully_completed = []
    for card in all_cards:
        squares_with_tasks = [square for square in card.squares if square.task]
        if squares_with_tasks and all(square.is_completed for square in squares_with_tasks):
            fully_completed.append(card)
    
    return fully_completed


async def get_completed_tasks_count(user_id: str) -> int:
    """Get the total count of completed tasks across all bingo cards"""
    all_cards = await _get_all_bingo_cards(user_id)
    
    total_completed = 0
    for card in all_cards:
        for square in card.squares:
            if square.task and square.is_completed:
                total_completed += 1
    
    return total_completed


async def get_completed_bingo_cards(user_id: str) -> list[BingoCard]:
    """Get all bingo cards for a user that have at least one completed task
    
    This is kept for backward compatibility with the summary generation service.
    """
    all_cards = await _get_all_bingo_cards(user_id)
    
    cards_with_progress = []
    for card in all_cards:
        squares_with_tasks = [square for square in card.squares if square.task]
        if squares_with_tasks and any(square.is_completed for square in squares_with_tasks):
            cards_with_progress.append(card)
    
    return cards_with_progress


async def get_last_activity_timestamp(user_id: str) -> Optional[datetime]:
    """Get the timestamp of the most recent activity submission"""
    try:
        activities, _ = await activity_history_service.get_user_activities(
            user_id=user_id,
            limit=1,
            offset=0
        )
        if activities and len(activities) > 0:
            return activities[0].submitted_at
    except Exception as e:
        logger.warning(f"Failed to get last activity timestamp: {e}")
    return None


async def get_existing_summary(user_id: str) -> Optional[UserSummary]:
    """Get existing summary from database if it exists"""
    db = get_database()
    
    summary_doc = await db.summaries.find_one({"user_id": user_id})
    
    if not summary_doc:
        return None
    
    # Convert MongoDB document to UserSummary
    # Handle datetime conversion
    if "generated_at" in summary_doc and summary_doc["generated_at"]:
        if isinstance(summary_doc["generated_at"], str):
            summary_doc["generated_at"] = datetime.fromisoformat(summary_doc["generated_at"])
    if "last_activity_timestamp" in summary_doc and summary_doc["last_activity_timestamp"]:
        if isinstance(summary_doc["last_activity_timestamp"], str):
            summary_doc["last_activity_timestamp"] = datetime.fromisoformat(summary_doc["last_activity_timestamp"])
    if "created_at" in summary_doc and summary_doc["created_at"]:
        if isinstance(summary_doc["created_at"], str):
            summary_doc["created_at"] = datetime.fromisoformat(summary_doc["created_at"])
    if "updated_at" in summary_doc and summary_doc["updated_at"]:
        if isinstance(summary_doc["updated_at"], str):
            summary_doc["updated_at"] = datetime.fromisoformat(summary_doc["updated_at"])
    
    # Convert exercise types
    exercise_types = []
    for et in summary_doc.get("common_exercise_types", []):
        exercise_types.append(ExerciseTypeFrequency(**et))
    summary_doc["common_exercise_types"] = exercise_types
    
    # Handle backward compatibility: convert old schema to new schema
    if "summary_text" in summary_doc or "fitness_persona" in summary_doc:
        # Old schema detected - convert to new schema
        if "title" not in summary_doc:
            summary_doc["title"] = summary_doc.get("fitness_persona", "Your Fitness Journey")
        if "welcome_message" not in summary_doc:
            summary_doc["welcome_message"] = "Welcome to your fitness journey!"
        if "journey_details" not in summary_doc:
            summary_doc["journey_details"] = summary_doc.get("summary_text", "")
    
    # Handle backward compatibility for count fields
    if "fully_completed_bingo_cards_count" not in summary_doc:
        # Try to migrate from old field name
        if "completed_bingo_cards_count" in summary_doc:
            summary_doc["fully_completed_bingo_cards_count"] = summary_doc["completed_bingo_cards_count"]
        else:
            summary_doc["fully_completed_bingo_cards_count"] = 0
    if "completed_tasks_count" not in summary_doc:
        summary_doc["completed_tasks_count"] = 0
    
    return UserSummary(**summary_doc)


async def save_summary(summary: UserSummary) -> UserSummary:
    """Save summary to database"""
    db = get_database()
    
    # Convert to dict for MongoDB
    summary_dict = summary.model_dump(exclude={"user_id"}, mode='python')
    summary_dict["user_id"] = summary.user_id
    
    # Check if summary exists
    existing = await db.summaries.find_one({"user_id": summary.user_id})
    
    if existing:
        # Update existing summary
        await db.summaries.update_one(
            {"user_id": summary.user_id},
            {"$set": summary_dict}
        )
    else:
        # Insert new summary
        await db.summaries.insert_one(summary_dict)
    
    return summary


def check_needs_regeneration(
    existing_summary: Optional[UserSummary],
    last_activity_timestamp: Optional[datetime]
) -> bool:
    """Check if summary needs regeneration based on new activities"""
    if not existing_summary:
        return True  # No summary exists, needs generation
    
    if not last_activity_timestamp:
        return False  # No activities, no regeneration needed
    
    # If summary's last_activity_timestamp is None, regenerate
    if not existing_summary.last_activity_timestamp:
        return True
    
    # Regenerate if new activities exist after summary was generated
    if last_activity_timestamp > existing_summary.last_activity_timestamp:
        return True
    
    return False


@router.get("/users/{user_id}/summary", response_model=SummaryResponse)
async def get_user_summary(
    user_id: str,
    regenerate: bool = Query(default=False, description="Force regeneration even if current")
):
    """Get or generate user's fitness journey summary
    
    - If summary doesn't exist, generates a new one
    - If summary exists but is outdated (new activities since last generation), automatically regenerates
    - If regenerate=true, forces regeneration even if current
    """
    # For now, only support the hardcoded user
    if user_id != HARDCODED_USER_ID:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Get user profile
        try:
            profile = await profile_service.get_profile(user_id)
            sport_profile = profile.get("sport_profile")
        except HTTPException:
            sport_profile = None
        
        # Get completed bingo cards (for LLM context - cards with at least one completed task)
        completed_cards = await get_completed_bingo_cards(user_id)
        
        # Calculate counts
        fully_completed_cards = await get_fully_completed_bingo_cards(user_id)
        fully_completed_count = len(fully_completed_cards)
        completed_tasks_count = await get_completed_tasks_count(user_id)
        
        # Get last activity timestamp
        last_activity_timestamp = await get_last_activity_timestamp(user_id)
        
        # Get existing summary
        existing_summary = await get_existing_summary(user_id)
        
        # Check if regeneration is needed
        needs_regeneration = regenerate or check_needs_regeneration(
            existing_summary,
            last_activity_timestamp
        )
        
        # Note: We allow summary generation even with no completed cards (for beginner personas)
        # The LLM will handle this case gracefully
        
        # Generate or use existing summary
        if needs_regeneration:
            logger.info(f"Generating summary for user {user_id} (regenerate={regenerate})")
            
            # Generate new summary
            request = SummaryGenerationRequest(
                user_id=user_id,
                sport_profile=sport_profile,
                completed_cards=completed_cards,
                last_activity_timestamp=last_activity_timestamp
            )
            
            summary = await summary_service.generate_summary(
                request,
                fully_completed_count=fully_completed_count,
                completed_tasks_count=completed_tasks_count
            )
            
            # Save to database
            summary = await save_summary(summary)
        else:
            logger.info(f"Using existing summary for user {user_id}")
            summary = existing_summary
        
        # Convert to response format
        return SummaryResponse(
            user_id=summary.user_id,
            title=summary.title,
            welcome_message=summary.welcome_message,
            journey_details=summary.journey_details,
            new_activities=summary.new_activities,
            common_exercise_types=[
                {"type": et.type, "frequency": et.frequency}
                for et in summary.common_exercise_types
            ],
            fully_completed_bingo_cards_count=summary.fully_completed_bingo_cards_count,
            completed_tasks_count=summary.completed_tasks_count,
            generated_at=summary.generated_at,
            needs_regeneration=False  # Always false in response (already handled)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get/generate summary: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to generate summary. Please try again later."
        )
