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
