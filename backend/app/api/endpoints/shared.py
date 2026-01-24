"""
Shared bingo endpoints for creating, managing, and accepting challenge links.
"""
from fastapi import APIRouter, HTTPException
from datetime import datetime
import uuid
import logging

from app.core.database import get_database
from app.core.config import get_settings
from app.domain.models import (
    SharedBingo, SharedBingoSquare, SharedBingoCreateRequest,
    SharedBingoResponse, SharedBingoPreview, AcceptChallengeResponse,
    BingoCard, BingoSquare, VisibilityState
)

logger = logging.getLogger(__name__)

router = APIRouter()


def _validate_shared_bingo_request(request: SharedBingoCreateRequest):
    """Validate shared bingo creation request"""
    # Validate size
    valid_sizes = [1, 4, 9, 16, 25]  # 1x1, 2x2, 3x3, 4x4, 5x5
    if request.size not in valid_sizes:
        raise HTTPException(
            status_code=400,
            detail=f"Size must be one of {valid_sizes} (1x1, 2x2, 3x3, 4x4, 5x5)"
        )
    
    # Validate square count matches size
    if len(request.squares) != request.size:
        raise HTTPException(
            status_code=400,
            detail=f"Number of squares ({len(request.squares)}) must match size ({request.size})"
        )
    
    # Validate each square
    for i, square in enumerate(request.squares):
        # Task validation
        if not square.task or len(square.task.strip()) < 1:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Task is required")
        if len(square.task) > 500:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Task must be 500 characters or less")
        
        # Clue validation
        if not square.clue or len(square.clue.strip()) < 1:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Clue is required")
        if len(square.clue) > 200:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Clue must be 200 characters or less")
        
        # Completion criteria validation
        if not square.completion_criteria or len(square.completion_criteria.strip()) < 1:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Completion criteria is required")
        if len(square.completion_criteria) > 500:
            raise HTTPException(status_code=400, detail=f"Square {i+1}: Completion criteria must be 500 characters or less")


@router.post("/bingo/shared/{user_id}", response_model=SharedBingoResponse)
async def create_or_update_shared_bingo(user_id: str, request: SharedBingoCreateRequest):
    """
    Create or update a shared bingo for a user.
    Each user can have at most one shared bingo. Creating a new one replaces the existing one.
    """
    db = get_database()
    settings = get_settings()
    
    # Validate user exists
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate request
    _validate_shared_bingo_request(request)
    
    # Check if user already has a shared bingo
    existing = await db.shared_bingos.find_one({"user_id": user_id})
    
    now = datetime.utcnow()
    
    if existing:
        # Update existing shared bingo (keep same share_id)
        share_id = existing["share_id"]
        
        # Build squares with square_id
        squares_data = []
        for i, sq in enumerate(request.squares):
            squares_data.append({
                "square_id": i,
                "task": sq.task.strip(),
                "clue": sq.clue.strip(),
                "completion_criteria": sq.completion_criteria.strip(),
                "points": sq.points if sq.points else 10
            })
        
        await db.shared_bingos.update_one(
            {"user_id": user_id},
            {
                "$set": {
                    "size": request.size,
                    "squares": squares_data,
                    "updated_at": now
                }
            }
        )
        
        logger.info(f"Updated shared bingo for user {user_id}, share_id={share_id}")
    else:
        # Create new shared bingo
        share_id = str(uuid.uuid4())
        
        # Build squares with square_id
        squares_data = []
        for i, sq in enumerate(request.squares):
            squares_data.append({
                "square_id": i,
                "task": sq.task.strip(),
                "clue": sq.clue.strip(),
                "completion_criteria": sq.completion_criteria.strip(),
                "points": sq.points if sq.points else 10
            })
        
        shared_bingo_doc = {
            "share_id": share_id,
            "user_id": user_id,
            "creator_username": user.get("username", "Unknown"),
            "size": request.size,
            "squares": squares_data,
            "created_at": now,
            "updated_at": now
        }
        
        await db.shared_bingos.insert_one(shared_bingo_doc)
        logger.info(f"Created shared bingo for user {user_id}, share_id={share_id}")
    
    # Build share URL
    # Use a relative URL format that works with the frontend
    share_url = f"/?challenge={share_id}"
    
    return SharedBingoResponse(
        share_id=share_id,
        share_url=share_url,
        created_at=now
    )


@router.get("/bingo/shared/{share_id}", response_model=SharedBingoPreview)
async def get_shared_bingo(share_id: str):
    """
    Get a shared bingo by its share_id.
    This is a public endpoint used for previewing before acceptance.
    Only clues are returned, tasks and completion criteria are hidden.
    """
    db = get_database()
    
    # Validate share_id format (UUID)
    try:
        uuid.UUID(share_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid share_id format")
    
    shared_bingo = await db.shared_bingos.find_one({"share_id": share_id})
    
    if not shared_bingo:
        raise HTTPException(status_code=404, detail="Shared bingo not found")
    
    # Convert squares - only include clues for preview (hide tasks and criteria)
    squares = []
    for sq_data in shared_bingo.get("squares", []):
        squares.append(SharedBingoSquare(
            square_id=sq_data["square_id"],
            task="",  # Hidden in preview
            clue=sq_data["clue"],
            completion_criteria="",  # Hidden in preview
            points=sq_data.get("points", 10)
        ))
    
    return SharedBingoPreview(
        share_id=shared_bingo["share_id"],
        creator_username=shared_bingo["creator_username"],
        size=shared_bingo["size"],
        squares=squares
    )


@router.get("/bingo/shared/mine/{user_id}", response_model=SharedBingoPreview)
async def get_my_shared_bingo(user_id: str):
    """
    Get the user's own shared bingo for editing.
    """
    db = get_database()
    
    # Validate user exists
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    shared_bingo = await db.shared_bingos.find_one({"user_id": user_id})
    
    if not shared_bingo:
        raise HTTPException(status_code=404, detail="No shared bingo found for this user")
    
    # Convert squares
    squares = []
    for sq_data in shared_bingo.get("squares", []):
        squares.append(SharedBingoSquare(
            square_id=sq_data["square_id"],
            task=sq_data["task"],
            clue=sq_data["clue"],
            completion_criteria=sq_data["completion_criteria"],
            points=sq_data.get("points", 10)
        ))
    
    return SharedBingoPreview(
        share_id=shared_bingo["share_id"],
        creator_username=shared_bingo["creator_username"],
        size=shared_bingo["size"],
        squares=squares
    )


@router.delete("/bingo/shared/{user_id}")
async def delete_shared_bingo(user_id: str):
    """
    Delete the user's shared bingo.
    """
    db = get_database()
    
    # Validate user exists
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    result = await db.shared_bingos.delete_one({"user_id": user_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="No shared bingo found for this user")
    
    logger.info(f"Deleted shared bingo for user {user_id}")
    
    return {"deleted": True}


@router.post("/bingo/accept/{user_id}/{share_id}", response_model=AcceptChallengeResponse)
async def accept_challenge(user_id: str, share_id: str):
    """
    Accept a shared bingo challenge.
    This copies the shared bingo to the user's bingo_cards collection,
    replacing their current bingo for this month.
    """
    db = get_database()
    
    # Validate user exists
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate share_id format
    try:
        uuid.UUID(share_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid share_id format")
    
    # Get the shared bingo
    shared_bingo = await db.shared_bingos.find_one({"share_id": share_id})
    if not shared_bingo:
        raise HTTPException(status_code=404, detail="This challenge no longer exists")
    
    # Get current month
    current_month = datetime.utcnow().strftime("%Y-%m")
    
    # Delete existing bingo card for this user and month
    await db.bingo_cards.delete_many({
        "user_id": user_id,
        "month": current_month
    })
    
    # Create new bingo card from shared bingo
    now = datetime.utcnow()
    
    # Convert shared bingo squares to bingo squares
    squares = []
    for sq_data in shared_bingo.get("squares", []):
        squares.append({
            "square_id": sq_data["square_id"] + 1,  # BingoSquare uses 1-indexed
            "task": sq_data["task"],
            "clue": sq_data["clue"],
            "completion_criteria": sq_data["completion_criteria"],
            "is_completed": False,
            "completed_at": None,
            "points": sq_data.get("points", 10),
            "visibility": VisibilityState.CLUE.value,  # Show clue by default for shared bingos
            "purchased_clues": []
        })
    
    new_card = {
        "user_id": user_id,
        "month": current_month,
        "squares": squares,
        "total_points": 0,
        "summary": None,
        "created_at": now,
        "generated_at": None,
        "generation_metadata": None,
        "created_by": shared_bingo["creator_username"],
        "source_share_id": share_id
    }
    
    result = await db.bingo_cards.insert_one(new_card)
    card_id = str(result.inserted_id)
    
    logger.info(f"User {user_id} accepted challenge {share_id} from {shared_bingo['creator_username']}")
    
    return AcceptChallengeResponse(
        card_id=card_id,
        created_by=shared_bingo["creator_username"],
        message="Challenge accepted! Your new bingo is ready."
    )
