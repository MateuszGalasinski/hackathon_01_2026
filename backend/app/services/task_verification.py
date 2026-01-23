from abc import ABC, abstractmethod
from typing import List
import random

from app.domain.models import BingoCard, TaskVerificationResult


class TaskVerificationService(ABC):
    """Abstract interface for task verification service"""
    
    @abstractmethod
    async def verify_activity(
        self, 
        activity_description: str, 
        bingo_card: BingoCard
    ) -> List[TaskVerificationResult]:
        """Verify activity against all tasks in bingo card"""
        pass


class MockedTaskVerificationService(TaskVerificationService):
    """Mocked implementation of task verification service
    
    For MVP, this service:
    - Randomly determines fulfillment for 50% of tasks (on average)
    - Randomly selects 20% of non-fulfilled tasks as "close matches"
    - Generates appropriate feedback and precise clues
    - Optimized for 2x2 bingo cards (4 tasks) for fast response times
    """
    
    async def verify_activity(
        self, 
        activity_description: str, 
        bingo_card: BingoCard
    ) -> List[TaskVerificationResult]:
        """Verify activity against all tasks in bingo card using mocked logic"""
        results = []
        
        for square in bingo_card.squares:
            # Skip if task is not revealed (no task text available)
            if not square.task:
                continue
            
            # Randomly determine if task is fulfilled (50% probability)
            is_completed = random.random() < 0.5
            
            # If not completed, randomly determine if it's a close match (20% of non-fulfilled)
            is_close_match = False
            if not is_completed:
                is_close_match = random.random() < 0.2
            
            # Generate feedback and precise clue
            if is_completed:
                feedback = f"Great job! You completed the task: {square.task}."
                precise_clue = None
            elif is_close_match:
                # Generate generic precise clue based on task type
                precise_clue = self._generate_precise_clue(square.task)
                feedback = f"You're close! {precise_clue}"
            else:
                feedback = "Your activity doesn't match this task's requirements."
                precise_clue = None
            
            results.append(TaskVerificationResult(
                square_id=square.square_id,
                task=square.task,
                is_completed=is_completed,
                feedback=feedback,
                precise_clue=precise_clue,
                confidence_score=None  # Not used in mocked implementation
            ))
        
        return results
    
    def _generate_precise_clue(self, task: str) -> str:
        """Generate a generic precise clue based on task description"""
        task_lower = task.lower()
        
        # Extract task type and generate appropriate clue
        if "run" in task_lower or "km" in task_lower or "mile" in task_lower:
            # Running task
            if "5km" in task_lower or "5 km" in task_lower:
                return "The task requires running 5km, but you need to run a bit more."
            elif "10km" in task_lower or "10 km" in task_lower:
                return "The task requires running 10km, but you need to run more distance."
            else:
                return "You need to run the full distance specified in the task."
        
        elif "pull-up" in task_lower or "pullup" in task_lower:
            # Pull-up task
            if "3 sets" in task_lower or "3x" in task_lower:
                return "The task requires completing 3 sets of pull-ups. Make sure you complete all sets."
            else:
                return "You need to complete the full number of sets and repetitions specified."
        
        elif "set" in task_lower and ("rep" in task_lower or "repetition" in task_lower):
            # General strength training
            return "You need to complete all sets and repetitions as specified in the task."
        
        elif "minute" in task_lower or "min" in task_lower:
            # Duration-based task
            return "You need to complete the full duration specified in the task."
        
        elif "squat" in task_lower or "deadlift" in task_lower or "bench" in task_lower:
            # Specific exercise
            return "Make sure you complete the full exercise requirements as specified in the task."
        
        else:
            # Generic clue
            return "Your activity is close, but doesn't fully meet the task requirements. Review the task details and try again."
