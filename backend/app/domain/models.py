from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class VisibilityState(str, Enum):
    HIDDEN = "HIDDEN"
    CLUE = "CLUE"
    REVEALED = "REVEALED"


class User(BaseModel):
    user_id: str
    username: str
    password: str = ""  # Plain text password (no validation on login per PRD)
    fitness_preferences: dict = Field(default_factory=dict)
    sport_profile: Optional[str] = None  # Max 400 characters
    exploration_rate: float = Field(default=50.0, ge=0.0, le=100.0)  # 0-100%
    total_points: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    daily_free_clue_claims: Dict[str, str] = Field(default_factory=dict)  # Maps "YYYY-MM-DD" to "month:square_id"


class BingoSquare(BaseModel):
    square_id: int
    task: Optional[str] = None
    clue: Optional[str] = None
    completion_criteria: Optional[str] = None  # LLM-verifiable conditions for task completion
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    points: int = 0
    visibility: VisibilityState = VisibilityState.HIDDEN
    purchased_clues: List[str] = Field(default_factory=list)  # List of purchased/claimed clues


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
    created_by: str = "SportsAI"  # Attribution: username or "SportsAI"
    source_share_id: Optional[str] = None  # If copied from a shared bingo, the share_id


class TaskVerificationResult(BaseModel):
    square_id: int
    task: str
    clue: Optional[str] = None  # Clue text for display (mystery element)
    is_completed: bool
    feedback: str  # General feedback about how close the activity is
    precise_clue: Optional[str] = None  # More specific clue if close but not complete
    confidence_score: Optional[float] = None  # For future LLM implementation


class QAMessage(BaseModel):
    """Single message in a Q&A conversation"""
    role: str  # "ai" or "user"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class QASession(BaseModel):
    """Complete Q&A session for a single task"""
    square_id: int
    task: str
    clue: Optional[str] = None  # Clue text for display (mystery element)
    messages: List[QAMessage] = Field(default_factory=list)
    is_complete: bool = False
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class QARequest(BaseModel):
    """Request for user clarification on a task"""
    square_id: int
    task: str
    question: str
    question_number: int
    max_questions: int = 5


class QAResponse(BaseModel):
    """User's response to a Q&A question"""
    square_id: int
    question: str
    answer: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ActivitySubmission(BaseModel):
    activity_id: Optional[str] = None
    user_id: str
    description: str  # Max 300 words
    activity_date: datetime  # Automatically set to current day (UTC, date only, time set to 00:00:00)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)  # UTC timestamp
    completed_tasks: List[int] = []  # List of square_ids that were completed
    points_earned: int = 0
    verification_results: List[TaskVerificationResult] = []  # Results for all tasks checked (includes completed, close matches, and no matches)
    qa_sessions: List[QASession] = Field(default_factory=list)  # Q&A conversation history


class ExerciseTypeFrequency(BaseModel):
    """Exercise type with frequency count"""
    type: str
    frequency: int


class UserSummary(BaseModel):
    """User's fitness journey summary"""
    user_id: str
    title: str  # Fitness persona title
    welcome_message: str  # Short, encouraging welcome message
    journey_details: str  # More detailed description of journey
    new_activities: List[str]  # Activities that were new to the user
    common_exercise_types: List[ExerciseTypeFrequency]  # Top exercise types with frequencies
    fully_completed_bingo_cards_count: int = 0  # Number of fully completed bingo cards (all tasks done)
    completed_tasks_count: int = 0  # Total number of completed tasks across all cards
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity_timestamp: Optional[datetime] = None  # Track when last activity was before generation
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class SharedBingoSquare(BaseModel):
    """Square in a shared bingo template"""
    square_id: int
    task: str  # 1-500 characters
    clue: str  # 1-200 characters
    completion_criteria: str  # 1-500 characters
    points: int = 10


class SharedBingo(BaseModel):
    """User-created bingo template that can be shared via link"""
    share_id: Optional[str] = None  # UUID, unique identifier for sharing
    user_id: str  # Owner of the shared bingo
    creator_username: str  # Display name of creator
    size: int  # Number of squares (9, 16, 25 for 3x3, 4x4, 5x5)
    squares: List[SharedBingoSquare]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class SharedBingoCreateRequest(BaseModel):
    """Request model for creating/updating a shared bingo"""
    size: int  # 9, 16, or 25
    squares: List[SharedBingoSquare]


class SharedBingoResponse(BaseModel):
    """Response model for shared bingo creation"""
    share_id: str
    share_url: str
    created_at: datetime


class SharedBingoPreview(BaseModel):
    """Preview of a shared bingo for acceptance flow"""
    share_id: str
    creator_username: str
    size: int
    squares: List[SharedBingoSquare]


class AcceptChallengeResponse(BaseModel):
    """Response model for accepting a challenge"""
    card_id: str
    created_by: str
    message: str
