"""
LLM-based user journey summary generation service.

This service uses Google Gemini API to generate personalized fitness journey summaries
based on completed bingo cards and user's sport profile.
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, ValidationError
from google import genai
from google.genai import types
from app.core.config import get_settings
from app.domain.models import BingoCard, UserSummary, ExerciseTypeFrequency
from datetime import datetime
import json
import logging
import asyncio
import re

logger = logging.getLogger(__name__)


class SummaryGenerationRequest(BaseModel):
    """Request model for summary generation"""
    user_id: str
    sport_profile: Optional[str] = None
    completed_cards: List[BingoCard]
    last_activity_timestamp: Optional[datetime] = None


class ExerciseTypeDict(BaseModel):
    """Model for exercise type in LLM response"""
    type: str
    frequency: int


class LLMSummaryResponse(BaseModel):
    """Model for LLM summary generation response"""
    title: str  # Fitness persona title
    welcome_message: str  # Short, encouraging welcome message
    journey_details: str  # More detailed description of journey
    new_activities: List[str]
    common_exercise_types: List[ExerciseTypeDict]  # [{"type": "Strength Training", "frequency": 15}]


class SummaryGenerationService:
    """Service for generating user journey summaries using LLM"""
    
    def __init__(self):
        settings = get_settings()
        self.client = genai.Client(api_key=settings.GOOGLE_API_KEY)
        self.model_name = settings.GEMINI_MODEL or "gemini-2.5-flash"
        self.settings = settings
        self.system_prompt_template = self._load_system_prompt()
    
    def _load_system_prompt(self) -> str:
        """Load and return the system prompt template"""
        return """You are an expert fitness journey analyst for a gamified bingo application called "Mystery Bingo". Your role is to create engaging, personalized summaries of users' fitness journeys based on their completed bingo cards and sport profile.

=== SUMMARY GENERATION ===
Generate an engaging, personalized summary of the user's fitness journey in 3 parts:

1. **Title**: A catchy, meme-inspired fitness persona based on their activity patterns:
   - Be based on internet memes or fitness trends
   - Reflect the user's dominant activity patterns
   - Be fun, engaging, and shareable
   - Use the format: "The [Adjective] [Noun]" (e.g., "The Gains Goblin", "The Cardio Crusher")
   - Should be 3-5 words maximum

2. **Welcome Message**: A short, encouraging welcome message (1-2 sentences, approximately 50-100 characters):
   - Celebrates their achievements
   - Uses fun, motivating language
   - Is written in second person ("You", "Your")
   - Should be brief and uplifting

3. **Journey Details**: A more detailed description of their journey (2-3 paragraphs, approximately 200-400 characters):
   - Highlights patterns in their fitness activities
   - Celebrates their exploration and achievements
   - Uses fun, motivating language
   - Is written in second person ("You", "Your")
   - Feels personal and tailored to their specific journey

Persona categories (use as inspiration, but be creative):
- **Strength & Power:** "The Gains Goblin", "The Protein Powder Pro", "The Swole Soul", "The Bench Press Beast", "The Deadlift Demon", "The Squat Squad Leader", "The Powerlifter Pro", "The Muscle Maven", "The Iron Addict", "The Bulk King"
- **Cardio & Endurance:** "The Cardio Crusher", "The Runner Rabbit", "The Marathon Maniac", "The Treadmill Terror", "The Cycling Cyclone", "The Endurance Enthusiast", "The Sweat Slinger", "The Distance Demon", "The Pace Pusher", "The Heart Rate Hero"
- **Flexibility & Balance:** "The Flexibility Fiend", "The Yoga Yogi", "The Stretch Specialist", "The Balance Boss", "The Zen Master", "The Contortionist", "The Mobility Maestro", "The Flexibility Freak", "The Bendy Beast", "The Limber Legend"
- **CrossFit & HIIT:** "The CrossFit Chad", "The WOD Warrior", "The Burpee Bandit", "The HIIT Hero", "The Box Beast", "The AMRAP Addict", "The Metcon Monster", "The Functional Fitness Fanatic", "The Intensity Icon", "The Sweat Session Savage"
- **Variety & Exploration:** "The Fitness Explorer", "The Activity Adventurer", "The Variety Vibe", "The Jack of All Gains", "The Fitness Chameleon", "The Mix Master", "The Switch-Up Specialist", "The All-Rounder", "The Fitness Nomad", "The Try-It-All Titan"
- **Specialized Sports:** "The Climbing Crusher", "The Swimming Shark", "The Cycling Cyclone", "The Rowing Ruler", "The Boxing Beast", "The Martial Arts Master", "The Dance Dynamo", "The Tennis Titan", "The Basketball Baller", "The Soccer Star"
- **Mindful & Recovery:** "The Rest Day Rebel", "The Recovery Ruler", "The Meditation Master", "The Chill Champion", "The Balance Builder", "The Mindful Mover", "The Zen Warrior", "The Peaceful Powerhouse", "The Calm Crusher", "The Serenity Seeker"
- **Dedication & Consistency:** "The No Days Off Nomad", "The Consistency King", "The Daily Dedicator", "The Habit Hero", "The Routine Ruler", "The Discipline Demon", "The Commitment Crusher", "The Persistence Pro", "The Steady Stalwart", "The Reliable Rep"
- **Beginner & Growth:** "The Fitness Freshman", "The Newbie Navigator", "The Starter Strong", "The Growth Guru", "The Progress Pro", "The Journey Juggernaut", "The First Steps Fighter", "The Beginner Beast", "The Learning Legend", "The Improvement Icon"

Choose the persona that best matches the user's activity patterns. If they show multiple patterns, pick the dominant one or create a creative combination.

=== NEW ACTIVITIES IDENTIFICATION ===
Identify activities that were NEW to the user (not mentioned in their original sport profile):
- Compare completed tasks from bingo cards with the user's sport profile
- If no sport profile exists, all activities are considered "new"
- List 3-10 new activities (or fewer if less available)
- Use the exact task names from the bingo cards
- Celebrate exploration and trying new things

=== EXERCISE TYPE ANALYSIS ===
Analyze the user's completed tasks and identify the most frequently fulfilled types of exercises:
- Group similar activities into categories (e.g., "Running", "Strength Training", "Yoga", "Swimming", "Cardio", "Flexibility")
- Count how many tasks fall into each category
- Identify the top 3-5 exercise types
- Provide frequency counts for each type

Examples of exercise type categories:
- Strength Training (weight lifting, pull-ups, push-ups, squats, deadlifts, etc.)
- Cardio (running, jogging, cycling, rowing, etc.)
- Flexibility (yoga, stretching, mobility work, etc.)
- Endurance (long-distance activities, sustained efforts, etc.)
- Balance (balance exercises, coordination work, etc.)
- HIIT/CrossFit (high-intensity interval training, WODs, etc.)
- Swimming (all swimming activities)
- Sports (basketball, tennis, soccer, etc.)

=== OUTPUT FORMAT ===
Return your response as valid JSON with the following structure:

{{
  "title": "The [Adjective] [Noun]",
  "welcome_message": "Short, encouraging welcome message (1-2 sentences)",
  "journey_details": "More detailed description of their journey (2-3 paragraphs)",
  "new_activities": ["Activity 1", "Activity 2", ...],
  "common_exercise_types": [
    {{"type": "Strength Training", "frequency": 15}},
    {{"type": "Cardio", "frequency": 12}},
    ...
  ]
}}

=== EDGE CASES ===
- If user has no completed cards: Generate a beginner-focused title, encouraging welcome message, and journey details about starting their fitness journey
- If user has no sport profile: All activities are considered "new"
- If user has only one completed card: Focus on that card's activities, acknowledge it's early in their journey
- If activities are very diverse: Use "Variety & Exploration" persona category

=== QUALITY REQUIREMENTS ===
- Summary must be engaging and personalized
- Persona must be fun and meme-inspired
- New activities list must be accurate
- Exercise types must reflect actual patterns
- All output must be in valid JSON format
"""
    
    def _build_prompt(self, request: SummaryGenerationRequest) -> str:
        """Build the complete prompt with system instructions and user context"""
        prompt = self.system_prompt_template
        
        # Add user context
        user_context = "=== USER CONTEXT ===\n\n"
        
        # Add sport profile if available
        if request.sport_profile and request.sport_profile.strip():
            sanitized_profile = self._sanitize_user_input(request.sport_profile)
            user_context += f"User's Sport Profile:\n{sanitized_profile}\n\n"
        else:
            user_context += "User's Sport Profile: Not provided (user hasn't set a sport profile)\n\n"
        
        # Add completed bingo cards information
        if not request.completed_cards:
            user_context += "Completed Bingo Cards: None (user hasn't completed any bingo cards yet)\n"
            user_context += "\nNote: Generate a beginner-focused persona and encouraging message about starting their fitness journey."
        else:
            user_context += f"Completed Bingo Cards: {len(request.completed_cards)} card(s)\n\n"
            
            # List all completed tasks from all cards
            all_completed_tasks = []
            for card in request.completed_cards:
                for square in card.squares:
                    if square.is_completed and square.task:
                        all_completed_tasks.append({
                            "task": square.task,
                            "month": card.month,
                            "completed_at": square.completed_at.isoformat() if square.completed_at else None
                        })
            
            if all_completed_tasks:
                user_context += f"Total Completed Tasks: {len(all_completed_tasks)}\n\n"
                user_context += "Completed Tasks (from all bingo cards):\n"
                for i, task_info in enumerate(all_completed_tasks, 1):
                    user_context += f"{i}. {task_info['task']} (Month: {task_info['month']}"
                    if task_info['completed_at']:
                        user_context += f", Completed: {task_info['completed_at']}"
                    user_context += ")\n"
            else:
                user_context += "Note: No completed tasks found in the cards.\n"
        
        prompt += "\n\n" + user_context
        
        return prompt
    
    def _sanitize_user_input(self, text: str) -> str:
        """Sanitize user input to prevent prompt injection"""
        if not text:
            return ""
        # Remove potential injection patterns
        text = text.replace('"""', '').replace("'''", '')
        text = text.replace('\n', ' ').replace('\r', ' ')
        # Limit length
        text = text[:500]  # Reasonable limit
        return text
    
    async def _call_llm_with_retry(
        self, 
        prompt: str, 
        max_retries: int = None
    ) -> str:
        """Call LLM API with exponential backoff retry logic"""
        if max_retries is None:
            max_retries = self.settings.LLM_MAX_RETRIES
        
        for attempt in range(max_retries):
            try:
                # Use asyncio to make the sync call with timeout
                loop = asyncio.get_event_loop()
                response = await asyncio.wait_for(
                    loop.run_in_executor(None, self._call_llm, prompt),
                    timeout=self.settings.LLM_TIMEOUT_SECONDS
                )
                return response
            except asyncio.TimeoutError:
                logger.warning(f"LLM timeout on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)
                else:
                    raise TimeoutError("LLM generation timed out after retries")
            except Exception as e:
                logger.error(f"LLM error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    await asyncio.sleep(wait_time)
                else:
                    raise
    
    def _get_response_schema(self) -> Dict:
        """Generate JSON schema for structured output from Pydantic model"""
        return LLMSummaryResponse.model_json_schema()
    
    def _call_llm(self, prompt: str) -> str:
        """Make synchronous call to LLM with structured output"""
        try:
            # Get JSON schema for structured output
            response_schema = self._get_response_schema()
            
            # Use structured output to enforce JSON schema compliance
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=self.settings.GEMINI_TEMPERATURE,
                    top_p=self.settings.GEMINI_TOP_P,
                    top_k=self.settings.GEMINI_TOP_K,
                    response_mime_type="application/json",  # Force JSON output
                    response_schema=response_schema,  # Enforce schema compliance
                )
            )
            
            # Extract text from response
            if hasattr(response, 'parsed') and response.parsed is not None:
                return json.dumps(response.parsed, default=str)
            elif hasattr(response, 'text') and response.text:
                return response.text
            elif hasattr(response, 'candidates') and response.candidates:
                if len(response.candidates) > 0:
                    candidate = response.candidates[0]
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        if len(candidate.content.parts) > 0:
                            return candidate.content.parts[0].text
            return str(response.text) if hasattr(response, 'text') else str(response)
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            raise ValueError(f"Failed to call LLM: {str(e)}")
    
    def _parse_llm_response(self, response: str) -> LLMSummaryResponse:
        """Parse LLM JSON response with structured output validation"""
        json_str = response.strip()
        
        # Remove any markdown code blocks if present
        if json_str.startswith("```json"):
            json_str = json_str[7:]
        if json_str.startswith("```"):
            json_str = json_str[3:]
        if json_str.endswith("```"):
            json_str = json_str[:-3]
        json_str = json_str.strip()
        
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Response text: {response[:500]}")
            # Try repair as fallback
            json_str = self._repair_json(json_str)
            try:
                data = json.loads(json_str)
            except json.JSONDecodeError:
                raise ValidationError(f"Invalid JSON response from LLM: {str(e)}")
        
        # Use Pydantic validation for automatic structure validation
        try:
            return LLMSummaryResponse.model_validate(data)
        except ValidationError as e:
            logger.error(f"Validation error for LLM response: {e}")
            logger.error(f"Response data: {json.dumps(data, indent=2)[:1000]}")
            raise ValidationError(f"LLM response validation failed: {str(e)}")
    
    def _repair_json(self, json_str: str) -> str:
        """Attempt to repair common JSON issues"""
        # Remove trailing commas before closing braces/brackets
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        # Fix single quotes to double quotes (basic)
        json_str = json_str.replace("'", '"')
        return json_str
    
    def _create_user_summary(
        self, 
        response: LLMSummaryResponse, 
        request: SummaryGenerationRequest,
        fully_completed_count: int = 0,
        completed_tasks_count: int = 0
    ) -> UserSummary:
        """Convert LLM response to UserSummary domain model"""
        # Convert exercise types to ExerciseTypeFrequency objects
        exercise_types = []
        for et in response.common_exercise_types:
            exercise_types.append(ExerciseTypeFrequency(
                type=et.type,
                frequency=et.frequency
            ))
        
        return UserSummary(
            user_id=request.user_id,
            title=response.title,
            welcome_message=response.welcome_message,
            journey_details=response.journey_details,
            new_activities=response.new_activities,
            common_exercise_types=exercise_types,
            fully_completed_bingo_cards_count=fully_completed_count,
            completed_tasks_count=completed_tasks_count,
            generated_at=datetime.utcnow(),
            last_activity_timestamp=request.last_activity_timestamp,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
    
    async def generate_summary(
        self, 
        request: SummaryGenerationRequest,
        fully_completed_count: int = 0,
        completed_tasks_count: int = 0
    ) -> UserSummary:
        """Generate a complete user journey summary using LLM"""
        start_time = datetime.utcnow()
        
        # Build prompt with user context
        prompt = self._build_prompt(request)
        
        # Call LLM with retry logic
        response_text = await self._call_llm_with_retry(prompt)
        
        # Parse and validate response
        parsed_response = self._parse_llm_response(response_text)
        
        # Convert to UserSummary model
        summary = self._create_user_summary(
            parsed_response, 
            request,
            fully_completed_count=fully_completed_count,
            completed_tasks_count=completed_tasks_count
        )
        
        # Log generation time
        generation_time = (datetime.utcnow() - start_time).total_seconds()
        logger.info(f"Summary generated for user {request.user_id} in {generation_time:.2f} seconds")
        
        return summary
