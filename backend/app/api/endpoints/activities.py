from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import List, Optional, Dict
from bson import ObjectId
import logging

from app.core.database import get_database
from app.domain.models import ActivitySubmission, BingoCard, BingoSquare, QAResponse, QASession, QAMessage
from app.services.task_verification import get_task_verification_service
from app.services.activity_history import ActivityHistoryService

logger = logging.getLogger(__name__)

router = APIRouter()
verification_service = get_task_verification_service()
activity_history_service = ActivityHistoryService()


class QAResponseRequest(BaseModel):
    """Request model for Q&A response"""
    square_id: int
    question: str
    answer: str


class ActivitySubmissionRequest(BaseModel):
    description: str = Field(..., min_length=1, max_length=2000)
    qa_responses: Optional[List[QAResponseRequest]] = None
    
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


@router.post("/users/{user_id}/activities")
async def submit_activity(user_id: str, request: ActivitySubmissionRequest):
    """Submit an activity description for task verification
    
    Two-phase commit flow with Q&A support:
    
    Phase 1 - Initial Submission (qa_responses is None):
        - Verifies activity against all tasks
        - If followup questions are needed: Returns qa_requests with qa_active=True
        - NO COMMIT: Tasks are NOT marked complete, activity is NOT saved
        - User must answer questions before commit can happen
    
    Phase 2 - Q&A Continuation (qa_responses provided):
        - Re-verifies activity using original description + ALL Q&A responses (cumulative)
        - If more questions needed: Returns new qa_requests with qa_active=True
        - NO COMMIT: Tasks are NOT marked complete, activity is NOT saved
        - Process repeats until no more questions
    
    Phase 3 - Final Commit (no more qa_requests):
        - Final verification results are determined
        - COMMIT: Tasks are marked as completed in database
        - COMMIT: Activity submission is saved to history
        - Returns final response with all results
    
    Important: Commit only happens when Q&A is complete (no qa_requests).
    This ensures tasks are only marked complete after full verification with all clarifying information.
    """
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Determine if this is initial submission or Q&A continuation
        is_initial_submission = request.qa_responses is None or len(request.qa_responses) == 0
        
        if is_initial_submission:
            logger.info(f"Activity submission started for user {user_id} (initial submission)")
        else:
            # Safe to access len() here because is_initial_submission=False means qa_responses is not None
            qa_count = len(request.qa_responses) if request.qa_responses is not None else 0
            logger.info(f"Activity submission continued for user {user_id} (Q&A phase, {qa_count} responses)")
        
        # Get current month bingo card
        bingo_card = await get_current_month_bingo_card(user_id)
        
        # Convert Q&A responses if provided
        qa_responses = None
        if request.qa_responses:
            # Validate Q&A response structure
            for qa in request.qa_responses:
                if not qa.square_id or not qa.question or not qa.answer:
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid Q&A response: square_id, question, and answer are required"
                    )
            
            qa_responses = [
                QAResponse(
                    square_id=qa.square_id,
                    question=qa.question,
                    answer=qa.answer,
                    timestamp=datetime.utcnow()
                )
                for qa in request.qa_responses
            ]
            logger.debug(f"Processing {len(qa_responses)} Q&A responses for verification")
        
        # Check if using AI verification service (Q&A only works with AI)
        from app.services.task_verification import AITaskVerificationService
        use_qa = isinstance(verification_service, AITaskVerificationService)
        
        # Perform verification with appropriate method
        if use_qa and qa_responses is not None:
            # Continue Q&A flow: Re-verify with original description + all Q&A responses
            logger.debug("Re-verifying activity with Q&A context (cumulative responses)")
            verification_results, qa_requests = await verification_service.verify_activity_with_qa(
                request.description,
                bingo_card,
                qa_responses
            )
        elif use_qa:
            # Initial submission with Q&A support
            logger.debug("Initial verification with Q&A support enabled")
            verification_results, qa_requests = await verification_service.verify_activity_with_qa(
                request.description,
                bingo_card,
                None
            )
        else:
            # Standard verification (no Q&A for mocked service)
            logger.debug("Standard verification (no Q&A support)")
            verification_results = await verification_service.verify_activity(
                request.description,
                bingo_card
            )
            qa_requests = []
        
        # Filter out tasks that are already completed
        # Check which tasks are newly completed (not already completed in database)
        completed_square_ids = []
        for result in verification_results:
            # Add clue information to each verification result (for display on frontend)
            square = next(
                (s for s in bingo_card.squares if s.square_id == result.square_id),
                None
            )
            if square:
                # Add clue to result (for mystery display)
                result.clue = square.clue
                
                # Check if task is already completed
                if result.is_completed:
                    if not square.is_completed:
                        completed_square_ids.append(result.square_id)
                    elif square.is_completed:
                        # Task already completed - update feedback
                        result.is_completed = False
                        result.feedback = f"This task was already completed on {square.completed_at.strftime('%Y-%m-%d') if square.completed_at else 'previously'}."
                        result.precise_clue = None
        
        if completed_square_ids:
            logger.debug(f"Verification found {len(completed_square_ids)} newly completed tasks: {completed_square_ids}")
        
        # Build Q&A sessions from responses (for final commit)
        qa_sessions = []
        if qa_responses:
            # Group Q&A responses by square_id
            qa_by_square: Dict[int, List[QAResponse]] = {}
            for qa in qa_responses:
                if qa.square_id not in qa_by_square:
                    qa_by_square[qa.square_id] = []
                qa_by_square[qa.square_id].append(qa)
            
            # Build Q&A sessions
            for square_id, responses in qa_by_square.items():
                square = next((s for s in bingo_card.squares if s.square_id == square_id), None)
                if square:
                    messages = []
                    for qa in responses:
                        messages.append(QAMessage(role="ai", content=qa.question, timestamp=qa.timestamp))
                        messages.append(QAMessage(role="user", content=qa.answer, timestamp=qa.timestamp))
                    
                    # Check if Q&A is complete (no more questions for this task)
                    is_complete = not any(qr.square_id == square_id for qr in qa_requests)
                    
                    session = QASession(
                        square_id=square_id,
                        task=square.task or "",  # Ensure task is not None
                        clue=square.clue,  # Include clue for display
                        messages=messages,
                        is_complete=is_complete,
                        started_at=messages[0].timestamp if messages else datetime.utcnow(),
                        completed_at=datetime.utcnow() if is_complete else None
                    )
                    qa_sessions.append(session)
        
        # ========================================================================
        # GUARD: If Q&A is still active, return early WITHOUT COMMIT
        # ========================================================================
        # This prevents any database writes (task completion, activity save) until
        # Q&A is complete. The user must answer all questions before commit happens.
        if qa_requests:
            logger.info(f"Q&A still active: {len(qa_requests)} question(s) remaining. Returning early (NO COMMIT).")
            return {
                "qa_requests": [qa.model_dump(mode='json') for qa in qa_requests],
                "verification_results": [r.model_dump(mode='json') for r in verification_results],
                "qa_active": True
            }
        
        # ========================================================================
        # COMMIT PHASE: Q&A is complete, proceed with final commit
        # ========================================================================
        # Only reached when qa_requests is empty (no more questions).
        # At this point, we have final verification results and can safely commit.
        logger.info("Q&A complete. Proceeding with commit (marking tasks complete, saving activity).")
        
        # Calculate points (only for newly completed tasks)
        points_earned = await update_task_completion_and_points(
            user_id,
            bingo_card,
            completed_square_ids
        )
        
        if points_earned > 0:
            logger.info(f"Marked {len(completed_square_ids)} task(s) as complete. Points earned: {points_earned}")
        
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
            verification_results=verification_results,
            qa_sessions=qa_sessions
        )
        
        # Save activity to history
        activity = await activity_history_service.save_activity(activity)
        logger.info(f"Activity saved successfully. Activity ID: {activity.activity_id}")
        
        # Return complete response with all fields
        # Use model_dump with mode='json' for proper JSON serialization (Pydantic v2)
        response_dict = activity.model_dump(mode='json')
        response_dict["qa_requests"] = []  # No more questions
        logger.info("Activity submission completed successfully")
        logger.debug(f"Returning response with keys: {list(response_dict.keys())}")
        return response_dict
        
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
    # Validate user exists
    db = get_database()
    user = await db.users.find_one({"user_id": user_id})
    if not user:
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
