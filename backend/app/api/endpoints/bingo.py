from fastapi import APIRouter, HTTPException, Request
from datetime import datetime
from pydantic import ValidationError
import logging
import json

from app.core.database import get_database
from app.core.config import get_settings
from app.domain.models import BingoCard, BingoSquare, VisibilityState
from app.services.bingo_generation import BingoGenerationService, TaskGenerationRequest
from app.services.user_profile import UserProfileService

logger = logging.getLogger(__name__)

router = APIRouter()
generation_service = BingoGenerationService()
profile_service = UserProfileService()


async def get_or_create_bingo_card(user_id: str, month: str) -> BingoCard:
    """Get existing bingo card or create a new one with mocked data"""
    db = get_database()
    
    # Try to find existing card
    card_doc = await db.bingo_cards.find_one({
        "user_id": user_id,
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
            generation_metadata=card_doc.get("generation_metadata"),
            created_by=card_doc.get("created_by", "SportsAI"),
            source_share_id=card_doc.get("source_share_id")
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
        user_id=user_id,
        month=month,
        squares=squares,
        total_points=0,
        created_at=datetime.utcnow(),
        created_by="SportsAI",
        source_share_id=None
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
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    card = await get_or_create_bingo_card(user_id, month)
    return card


@router.get("/users/{user_id}", response_model=dict)
async def get_user_info(user_id: str):
    """Get user information"""
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user["user_id"],
        "username": user.get("username", ""),
        "total_points": user.get("total_points", 0)
    }


@router.post("/bingo/generate", response_model=BingoCard)
async def generate_bingo_card(raw_request: Request):
    """Generate a new bingo card using LLM
    
    Note: card_size parameter is deprecated and ignored. Card size is now controlled
    by the BINGO_CARD_SIZE configuration parameter.
    """
    try:
        # Parse request body and check for deprecated card_size parameter
        body = await raw_request.json()
        
        # Check for deprecated card_size parameter
        if "card_size" in body:
            settings = get_settings()
            logger.warning(
                f"Deprecated 'card_size' parameter provided in request (value: {body.get('card_size')}). "
                f"Ignoring and using configured BINGO_CARD_SIZE={settings.BINGO_CARD_SIZE} instead. "
                f"Please remove 'card_size' from your request."
            )
            # Remove card_size from body so it doesn't cause validation errors
            body.pop("card_size", None)
        
        # Create request model from body (card_size already removed if present)
        try:
            request = TaskGenerationRequest(**body)
        except ValidationError as e:
            raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
        
        # Validate request
        if not request.user_id:
            raise HTTPException(status_code=400, detail="user_id is required")
        if not request.month:
            raise HTTPException(status_code=400, detail="month is required")
        
        # Validate month format (YYYY-MM)
        import re
        if not re.match(r'^\d{4}-\d{2}$', request.month):
            raise HTTPException(status_code=400, detail="month must be in format YYYY-MM")
        
        # Fetch user profile to use in generation (if not explicitly provided in request)
        # Note: TaskGenerationRequest defaults mean we can't distinguish "not provided" from "default",
        # so we always fetch profile and use it if available
        try:
            profile = await profile_service.get_profile(request.user_id)
            # Use profile data if not explicitly set in request (sport_profile defaults to None)
            if request.sport_profile is None:
                request.sport_profile = profile.get("sport_profile")
            # Always use profile exploration_rate if available (overrides default)
            request.exploration_rate = profile.get("exploration_rate", 50.0)
        except HTTPException:
            # User not found or no profile - use defaults from TaskGenerationRequest
            pass
        
        # Generate bingo card
        card = await generation_service.generate_bingo_card(request)
        
        # Save to database
        db = get_database()
        # Use model_dump with mode='python' to keep datetime objects (MongoDB compatible)
        card_dict = card.model_dump(exclude={"card_id"}, mode='python')
        # Ensure datetime objects are present
        if not card_dict.get("created_at"):
            card_dict["created_at"] = datetime.utcnow()
        if card.generated_at and not card_dict.get("generated_at"):
            card_dict["generated_at"] = card.generated_at
        result = await db.bingo_cards.insert_one(card_dict)
        card.card_id = str(result.inserted_id)
        
        return card
    except ValidationError as e:
        logger.error(f"Validation error during generation: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid generation: {str(e)}")
    except TimeoutError as e:
        logger.error(f"Generation timeout: {str(e)}")
        raise HTTPException(status_code=503, detail="Bingo card generation timed out. Please try again.")
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Bingo card generation failed. Please try again later.")


@router.post("/users/{user_id}/bingo/{month}/regenerate", response_model=BingoCard)
async def regenerate_bingo_card(user_id: str, month: str):
    """Regenerate the current month's bingo card with 4 elements and replace the existing card"""
    try:
        # Validate user_id
        db = get_database()
        user = await db.users.find_one({"user_id": user_id})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Validate month format (YYYY-MM)
        import re
        if not re.match(r'^\d{4}-\d{2}$', month):
            raise HTTPException(status_code=400, detail="month must be in format YYYY-MM")
        
        # Validate that month is current month
        current_month = datetime.utcnow().strftime("%Y-%m")
        if month != current_month:
            raise HTTPException(
                status_code=400, 
                detail=f"Only current month ({current_month}) can be regenerated"
            )
        
        # Find and delete existing card for this user and month
        existing_card = await db.bingo_cards.find_one({
            "user_id": user_id,
            "month": month
        })
        
        if existing_card:
            # Delete old card
            await db.bingo_cards.delete_one({
                "user_id": user_id,
                "month": month
            })
            logger.info(f"Deleted existing bingo card for user {user_id}, month {month}")
        
        # Fetch user profile
        sport_profile = None
        exploration_rate = 50.0
        try:
            profile = await profile_service.get_profile(user_id)
            sport_profile = profile.get("sport_profile")
            exploration_rate = profile.get("exploration_rate", 50.0)
        except HTTPException:
            # User not found or no profile - use defaults
            pass
        
        # Generate new bingo card using configured size
        request = TaskGenerationRequest(
            user_id=user_id,
            month=month,
            sport_profile=sport_profile,
            exploration_rate=exploration_rate
        )
        
        # Generate bingo card using existing service
        card = await generation_service.generate_bingo_card(request)
        
        # Save new card to database
        card_dict = card.model_dump(exclude={"card_id"}, mode='python')
        # Ensure datetime objects are present
        if not card_dict.get("created_at"):
            card_dict["created_at"] = datetime.utcnow()
        if card.generated_at and not card_dict.get("generated_at"):
            card_dict["generated_at"] = card.generated_at
        result = await db.bingo_cards.insert_one(card_dict)
        card.card_id = str(result.inserted_id)
        
        logger.info(f"Successfully regenerated bingo card for user {user_id}, month {month}")
        return card
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except ValidationError as e:
        logger.error(f"Validation error during regeneration: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid generation: {str(e)}")
    except TimeoutError as e:
        logger.error(f"Regeneration timeout: {str(e)}")
        raise HTTPException(status_code=503, detail="Bingo card regeneration timed out. Please try again.")
    except Exception as e:
        logger.error(f"Regeneration failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Bingo card regeneration failed. Please try again later.")
