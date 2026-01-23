from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class VisibilityState(str, Enum):
    HIDDEN = "HIDDEN"
    CLUE = "CLUE"
    REVEALED = "REVEALED"


class User(BaseModel):
    user_id: str
    username: str
    fitness_preferences: dict = Field(default_factory=dict)
    total_points: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)


class BingoSquare(BaseModel):
    square_id: int
    task: Optional[str] = None
    clue: Optional[str] = None
    completion_criteria: Optional[str] = None  # LLM-verifiable conditions for task completion
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    points: int = 0
    visibility: VisibilityState = VisibilityState.HIDDEN


class BingoCard(BaseModel):
    card_id: Optional[str] = None
    user_id: str
    month: str  # Format: "YYYY-MM"
    squares: List[BingoSquare]
    total_points: int = 0
    summary: Optional[str] = None  # 6-sentence summary of generated tasks
    created_at: datetime = Field(default_factory=datetime.utcnow)
    generated_at: Optional[datetime] = None  # Timestamp of LLM generation
    generation_metadata: Optional[dict] = None  # LLM model, parameters, generation time


class TaskVerificationResult(BaseModel):
    square_id: int
    task: str
    is_completed: bool
    feedback: str  # General feedback about how close the activity is
    precise_clue: Optional[str] = None  # More specific clue if close but not complete
    confidence_score: Optional[float] = None  # For future LLM implementation


class ActivitySubmission(BaseModel):
    activity_id: Optional[str] = None
    user_id: str
    description: str  # Max 300 words
    activity_date: datetime  # Automatically set to current day (UTC, date only, time set to 00:00:00)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)  # UTC timestamp
    completed_tasks: List[int] = []  # List of square_ids that were completed
    points_earned: int = 0
    verification_results: List[TaskVerificationResult] = []  # Results for all tasks checked (includes completed, close matches, and no matches)
