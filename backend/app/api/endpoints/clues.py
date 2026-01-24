"""
API endpoints for buyable clues feature.
"""
from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone
from typing import Dict
import logging

from app.core.database import get_database
from app.domain.models import BingoCard, BingoSquare
from app.services.clue_generation import ClueGenerationService

logger = logging.getLogger(__name__)

router = APIRouter()
clue_service = ClueGenerationService()

# Constants
CLUE_PRICE = 10
MAX_CLUES_PER_TASK = 5


def _get_current_utc_date() -> str:
    """Get current UTC date as YYYY-MM-DD string"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _get_next_utc_midnight() -> datetime:
    """Get next UTC midnight as datetime"""
    now = datetime.now(timezone.utc)
    tomorrow = now.replace(hour=0, minute=0, second=0, microsecond=0)
    if tomorrow <= now:
        tomorrow = tomorrow.replace(day=tomorrow.day + 1)
    return tomorrow


def _format_task_identifier(month: str, square_id: int) -> str:
    """Format task identifier as 'month:square_id'"""
    return f"{month}:{square_id}"


async def _get_bingo_card(user_id: str, month: str) -> BingoCard:
    """Get bingo card from database"""
    db = get_database()
    card_doc = await db.bingo_cards.find_one({
        "user_id": user_id,
        "month": month
    })
    
    if not card_doc:
        raise HTTPException(status_code=404, detail="Bingo card not found")
    
    # Convert MongoDB document to BingoCard
    squares = []
    for square_data in card_doc.get("squares", []):
        # Handle datetime conversion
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


async def _get_user(user_id: str) -> Dict:
    """Get user from database"""
    db = get_database()
    user_doc = await db.users.find_one({"user_id": user_id})
    
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user_doc


async def _can_claim_free_clue(user_id: str) -> bool:
    """Check if user can claim free clue today"""
    user_doc = await _get_user(user_id)
    daily_claims = user_doc.get("daily_free_clue_claims", {})
    current_date = _get_current_utc_date()
    
    # Check if free clue already claimed today
    return current_date not in daily_claims


@router.post("/users/{user_id}/bingo/{month}/tasks/{square_id}/clues/free")
async def claim_free_clue(user_id: str, month: str, square_id: int):
    """Claim free daily clue for a task"""
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get bingo card
    card = await _get_bingo_card(user_id, month)
    
    # Find the task
    square = None
    for sq in card.squares:
        if sq.square_id == square_id:
            square = sq
            break
    
    if not square:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Check if max clues reached
    current_clue_count = len(square.purchased_clues)
    if current_clue_count >= MAX_CLUES_PER_TASK:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum clues reached for this task ({MAX_CLUES_PER_TASK} clues)."
        )
    
    # Check if free clue already claimed today
    if not await _can_claim_free_clue(user_id):
        next_date = _get_next_utc_midnight().strftime("%Y-%m-%d")
        raise HTTPException(
            status_code=400,
            detail=f"Free clue already claimed today. Next free clue available on {next_date}."
        )
    
    # Generate clue
    try:
        # Task should always be present in the square, even if hidden
        if not square.task:
            raise HTTPException(
                status_code=400,
                detail="Task description not available for clue generation."
            )
        task_description = square.task
        clue_number = current_clue_count + 1
        clue = await clue_service.generate_clue(
            task=task_description,
            existing_clues=square.purchased_clues,
            clue_number=clue_number
        )
    except Exception as e:
        logger.error(f"Clue generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Clue generation failed. Please try again."
        )
    
    # Update bingo card with new clue
    db = get_database()
    clue_count = current_clue_count + 1
    
    # Add clue to square's purchased_clues list
    result = await db.bingo_cards.update_one(
        {
            "user_id": user_id,
            "month": month,
            "squares.square_id": square_id
        },
        {
            "$push": {"squares.$.purchased_clues": clue}
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Record free clue claim in user document
    current_date = _get_current_utc_date()
    task_identifier = _format_task_identifier(month, square_id)
    
    await db.users.update_one(
        {"user_id": user_id},
        {
            "$set": {
                f"daily_free_clue_claims.{current_date}": task_identifier,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    next_free_date = _get_next_utc_midnight().isoformat() + "Z"
    
    return {
        "clue": clue,
        "clue_count": clue_count,
        "next_free_clue_available": next_free_date
    }


@router.post("/users/{user_id}/bingo/{month}/tasks/{square_id}/clues/purchase")
async def purchase_clue(user_id: str, month: str, square_id: int):
    """Purchase a clue for 10 points"""
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user to check points
    user_doc = await _get_user(user_id)
    user_points = user_doc.get("total_points", 0)
    
    # Check if user has enough points
    if user_points < CLUE_PRICE:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient points. You need {CLUE_PRICE} points to buy a clue. You currently have {user_points} points."
        )
    
    # Get bingo card
    card = await _get_bingo_card(user_id, month)
    
    # Find the task
    square = None
    for sq in card.squares:
        if sq.square_id == square_id:
            square = sq
            break
    
    if not square:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Check if max clues reached
    current_clue_count = len(square.purchased_clues)
    if current_clue_count >= MAX_CLUES_PER_TASK:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum clues reached for this task ({MAX_CLUES_PER_TASK} clues)."
        )
    
    # Generate clue first (before deducting points)
    try:
        # Task should always be present in the square, even if hidden
        if not square.task:
            raise HTTPException(
                status_code=400,
                detail="Task description not available for clue generation."
            )
        task_description = square.task
        clue_number = current_clue_count + 1
        clue = await clue_service.generate_clue(
            task=task_description,
            existing_clues=square.purchased_clues,
            clue_number=clue_number
        )
    except Exception as e:
        logger.error(f"Clue generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Clue generation failed. Please try again."
        )
    
    # Atomic operation: deduct points and add clue
    db = get_database()
    clue_count = current_clue_count + 1
    
    # First, try to deduct points atomically (only if user has enough)
    points_result = await db.users.update_one(
        {
            "user_id": user_id,
            "total_points": {"$gte": CLUE_PRICE}
        },
        {
            "$inc": {"total_points": -CLUE_PRICE},
            "$set": {"updated_at": datetime.utcnow()}
        }
    )
    
    if points_result.matched_count == 0:
        # Points were insufficient or changed between check and update
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient points. You need {CLUE_PRICE} points to buy a clue."
        )
    
    # Add clue to square's purchased_clues list
    clue_result = await db.bingo_cards.update_one(
        {
            "user_id": user_id,
            "month": month,
            "squares.square_id": square_id
        },
        {
            "$push": {"squares.$.purchased_clues": clue}
        }
    )
    
    if clue_result.matched_count == 0:
        # Rollback: refund points if clue addition failed
        await db.users.update_one(
            {"user_id": user_id},
            {
                "$inc": {"total_points": CLUE_PRICE},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Get updated points balance
    updated_user = await db.users.find_one({"user_id": user_id})
    points_remaining = updated_user.get("total_points", 0)
    
    return {
        "clue": clue,
        "clue_count": clue_count,
        "points_remaining": points_remaining
    }


@router.get("/users/{user_id}/bingo/{month}/tasks/{square_id}/clues")
async def get_clues(user_id: str, month: str, square_id: int):
    """Get all clues for a task"""
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get bingo card
    card = await _get_bingo_card(user_id, month)
    
    # Find the task
    square = None
    for sq in card.squares:
        if sq.square_id == square_id:
            square = sq
            break
    
    if not square:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Get user info
    user_doc = await _get_user(user_id)
    user_points = user_doc.get("total_points", 0)
    
    # Check free clue eligibility
    can_claim_free = await _can_claim_free_clue(user_id)
    current_date = _get_current_utc_date()
    next_free_date = None
    
    if not can_claim_free:
        next_free_date = _get_next_utc_midnight().isoformat() + "Z"
    
    # Check if can purchase
    clue_count = len(square.purchased_clues)
    can_purchase = user_points >= CLUE_PRICE and clue_count < MAX_CLUES_PER_TASK
    
    return {
        "clues": square.purchased_clues,
        "clue_count": clue_count,
        "can_claim_free": can_claim_free,
        "next_free_clue_available": next_free_date,
        "can_purchase": can_purchase,
        "user_points": user_points
    }
