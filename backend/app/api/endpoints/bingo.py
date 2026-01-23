from fastapi import APIRouter, HTTPException
from datetime import datetime

from app.core.database import get_database
from app.domain.models import BingoCard, BingoSquare, VisibilityState

router = APIRouter()

# Hardcoded user for now
HARDCODED_USER_ID = "gym_bro_001"
HARDCODED_USERNAME = "Gym Bro"


async def get_or_create_bingo_card(month: str) -> BingoCard:
    """Get existing bingo card or create a new one with mocked data"""
    db = get_database()
    
    # Try to find existing card
    card_doc = await db.bingo_cards.find_one({
        "user_id": HARDCODED_USER_ID,
        "month": month
    })
    
    if card_doc:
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
        
        return BingoCard(
            card_id=str(card_doc["_id"]),
            user_id=card_doc["user_id"],
            month=card_doc["month"],
            squares=squares,
            total_points=card_doc.get("total_points", 0),
            created_at=created_at
        )
    
    # Create new mocked 2x2 bingo card
    squares = []
    for i in range(4):  # 2x2 = 4 squares
        squares.append(BingoSquare(
            square_id=i + 1,
            clue="clue",  # All squares show "clue" as text for mocked version
            visibility=VisibilityState.CLUE,
            is_completed=False,
            points=10
        ))
    
    new_card = BingoCard(
        user_id=HARDCODED_USER_ID,
        month=month,
        squares=squares,
        total_points=0,
        created_at=datetime.utcnow()
    )
    
    # Save to database
    card_dict = new_card.model_dump(exclude={"card_id"})
    card_dict["created_at"] = datetime.utcnow()
    result = await db.bingo_cards.insert_one(card_dict)
    
    new_card.card_id = str(result.inserted_id)
    return new_card


@router.get("/users/{user_id}/bingo/{month}", response_model=BingoCard)
async def get_bingo_card(user_id: str, month: str):
    """Get bingo card for a user and month"""
    # For now, only support the hardcoded user
    if user_id != HARDCODED_USER_ID:
        raise HTTPException(status_code=404, detail="User not found")
    
    card = await get_or_create_bingo_card(month)
    return card


@router.get("/users/{user_id}", response_model=dict)
async def get_user_info(user_id: str):
    """Get user information"""
    # For now, only support the hardcoded user
    if user_id != HARDCODED_USER_ID:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": HARDCODED_USER_ID,
        "username": HARDCODED_USERNAME
    }
