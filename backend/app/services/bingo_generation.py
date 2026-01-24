"""
LLM-based bingo card generation service.

This service uses Google Gemini API to generate personalized bingo tasks,
clues, summaries, and completion criteria for users.
"""
from typing import List, Dict, Optional
from pydantic import BaseModel, ValidationError
from google import genai
from google.genai import types
from app.core.config import get_settings
from app.domain.models import BingoCard, BingoSquare, VisibilityState
from datetime import datetime
import json
import logging
import asyncio
import re
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class TaskGenerationRequest(BaseModel):
    """Request model for bingo card generation"""
    user_id: str
    month: str
    # card_size removed - now controlled by BINGO_CARD_SIZE configuration
    user_profile: Optional[Dict] = None
    sport_profile: Optional[str] = None  # Max 400 characters
    exploration_rate: float = 50.0  # 0-100%


class GeneratedTask(BaseModel):
    """Model for a single generated task with clue and completion criteria"""
    task: str
    clue: str
    completion_criteria: str


class LLMGenerationResponse(BaseModel):
    """Model for LLM generation response"""
    tasks: List[GeneratedTask]
    summary: str


class BingoGenerationService:
    """Service for generating bingo cards using LLM"""
    
    def __init__(self):
        settings = get_settings()
        self.client = genai.Client(api_key=settings.GOOGLE_API_KEY)
        self.model_name = settings.GEMINI_MODEL or "gemini-2.5-flash"
        self.settings = settings
        self.system_prompt_template = self._load_system_prompt()
    
    def _load_system_prompt(self) -> str:
        """Load and return the system prompt template"""
        return """You are an expert fitness challenge generator for a gamified bingo application called "Mystery Bingo". Your role is to create personalized, engaging monthly fitness challenges that motivate users to diversify their workout routines.

=== TASK GENERATION ===
Generate exactly {card_size} unique fitness tasks for a monthly bingo card. Each task must:
- Be relevant to the user's fitness level, goals, and preferences
- Be appropriately challenging (not too easy, not impossible)
- Be clear, specific, and actionable
- Cover diverse fitness categories (cardio, strength training, flexibility, endurance, etc.)
- Avoid duplication - each task must be distinct in both content and approach. Double check each task against each other task to ensure they are not too similar.
- Consider user constraints (e.g., equipment availability, physical limitations)
- Be achievable within a month timeframe

Examples of good tasks:
- "Run 5km without breaks"
- "Complete 3 sets of 10 pull-ups"
- "Swim 20 laps in the pool"
- "Hold a 2-minute plank"
- "Complete a 45-minute yoga session"

=== CLUE GENERATION ===
For EACH task, generate a clue that:
- Hints at the task without fully revealing it
- Is distinct from all other clues on the card (no duplicate clues)
- Provides enough information for users to strategize their workouts
- Is engaging, motivating, and creates curiosity
- Uses different wording/phrasing than the task itself
- Typically 2-5 words or a short phrase

Examples:
- Task: "Run 5km without breaks" → Clue: "Endurance cardio challenge"
- Task: "Complete 3 sets of 10 pull-ups" → Clue: "Upper body strength test"
- Task: "Swim 20 laps in the pool" → Clue: "Aquatic endurance"

=== SUMMARY GENERATION ===
Generate a summary consisting of EXACTLY 6 sentences that:
- total length of the summary should be between 300 and 1000 characters
- Identifies patterns and themes across all generated tasks
- Highlights the variety of activities included
- It cannot describe specific tasks, because the tasks are hidden from the user
- It should contain a unobvious clue regarding the most unusual task from the list
- Provides context about the overall challenge focus for the month
- Accurately reflects the actual tasks that were generated
- Is coherent, readable

Note: If multiple tasks fall into the same category (e.g., two running tasks, multiple cardio activities), the summary should explicitly mention this pattern (e.g., "cardio in more than one way").

=== COMPLETION CRITERIA GENERATION ===
For EACH task, generate specific, measurable completion criteria that will be used by an LLM to verify if a user's activity description fulfills the task. The criteria must:

1. Be specific and unambiguous
2. Include measurable conditions:
   - Distance (e.g., "at least 5 kilometers")
   - Duration (e.g., "minimum 30 minutes")
   - Repetitions (e.g., "at least 3 sets of 10")
   - Intensity indicators (e.g., "without breaks", "continuous")
   - Exercise type (e.g., "running", "swimming", "weight lifting")
3. Define clear success conditions
4. Be verifiable from a natural language activity description
5. Include edge cases or important qualifiers (e.g., "without stopping", "consecutive", "in one session")

Format: Write as a clear, complete sentence or short paragraph that an LLM can use to evaluate user activities.

Examples:
- Task: "Run 5km without breaks"
  Criteria: "The user must complete a continuous run of at least 5 kilometers (5km) without stopping, walking, or taking breaks. The activity must be logged as running or jogging with a distance of 5km or greater, and the description must indicate no breaks were taken during the run."

- Task: "Complete 3 sets of 10 pull-ups"
  Criteria: "The user must complete exactly 3 sets of pull-ups, with each set containing at least 10 repetitions. The activity description must indicate completion of all 3 sets, and each set must have 10 or more pull-ups. Rest periods between sets are allowed, but all sets must be completed in the same workout session."

=== OUTPUT FORMAT ===
Return your response as valid JSON with the following structure:

{{
  "tasks": [
    {{
      "task": "Full task description",
      "clue": "Clue hint for the task",
      "completion_criteria": "Detailed, measurable criteria for task completion verification"
    }},
    ...
  ],
  "summary": "Exactly 6 sentences describing patterns and themes across all tasks. Must mention specific categories and variety. If multiple tasks share a category (e.g., multiple cardio activities), explicitly mention this pattern."
}}

=== USER CONTEXT ===
{user_context}

=== QUALITY REQUIREMENTS ===
- All tasks must be unique (no duplicates or near-duplicates)
- All clues must be distinct
- Summary must be exactly 6 sentences
- Completion criteria must be specific and measurable
- All output must be in valid JSON format
- Tasks should be diverse and cover multiple fitness categories
"""
    
    def _build_prompt(self, request: TaskGenerationRequest) -> str:
        """Build the complete prompt with system instructions and user context"""
        # Use configured card size from settings
        card_size = self.settings.BINGO_CARD_SIZE
        
        user_profile = request.user_profile or {}
        
        # Sanitize user input to prevent prompt injection
        sanitized_profile = self._sanitize_user_input(user_profile)
        
        # Build user context string
        fitness_level = sanitized_profile.get("fitness_level", "INTERMEDIATE")
        goals = sanitized_profile.get("goals", ["general fitness"])
        preferences = sanitized_profile.get("preferences", [])
        constraints = sanitized_profile.get("constraints", [])
        
        user_context = f"""User Profile:
- Fitness Level: {fitness_level}
- Primary Goals: {', '.join(goals) if isinstance(goals, list) else goals}
- Preferences: {', '.join(preferences) if isinstance(preferences, list) else preferences}
- Constraints: {', '.join(constraints) if isinstance(constraints, list) else constraints}"""
        
        # Add sport profile and exploration rate if provided
        exploration_section = ""
        if request.sport_profile and request.sport_profile.strip():
            # Sanitize sport profile
            sanitized_sport_profile = self._sanitize_user_input({"sport_profile": request.sport_profile}).get("sport_profile", "")
            if sanitized_sport_profile and sanitized_sport_profile.strip():
                # Calculate task distribution based on exploration rate
                total_tasks = card_size * card_size
                exploration_rate = request.exploration_rate
                related_percentage = 100.0 - exploration_rate
                related_count = round((related_percentage / 100.0) * total_tasks)
                exploration_count = total_tasks - related_count
                
                exploration_section = f"""

=== EXPLORATION RATE ===
The user has set an exploration rate of {exploration_rate}%.
This means:
- {related_percentage}% of tasks ({related_count} out of {total_tasks}) should be closely related to the user's sport profile: "{sanitized_sport_profile}"
- {exploration_rate}% of tasks ({exploration_count} out of {total_tasks}) should be different/unrelated to the user's typical activities

Related tasks should align with the user's described activities (e.g., if user does "jogging in the morning", related tasks could be running, cardio, endurance activities).
Unrelated tasks should explore different fitness domains (e.g., if user does running, unrelated tasks could be strength training, yoga, swimming, etc.)."""
        
        # Format the system prompt with card size and user context
        prompt = self.system_prompt_template.format(
            card_size=card_size * card_size,
            user_context=user_context
        )
        
        # Append exploration section if sport profile exists
        if exploration_section:
            prompt += exploration_section
        
        return prompt
    
    def _sanitize_user_input(self, user_data: Dict) -> Dict:
        """Sanitize user input to prevent prompt injection"""
        sanitized = {}
        
        for key, value in user_data.items():
            if isinstance(value, str):
                # Remove potential injection patterns
                value = value.replace('"""', '').replace("'''", '')
                value = value.replace('\n', ' ').replace('\r', ' ')
                # Limit length
                value = value[:500]  # Reasonable limit
            elif isinstance(value, list):
                # Sanitize list items
                sanitized_list = []
                for item in value:
                    if isinstance(item, str):
                        item = item.replace('"""', '').replace("'''", '')
                        item = item.replace('\n', ' ').replace('\r', ' ')
                        item = item[:200]
                    sanitized_list.append(item)
                value = sanitized_list[:20]  # Limit list size
            sanitized[key] = value
        
        return sanitized
    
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
        """Generate JSON schema for structured output from Pydantic model.
        
        This schema is used to enforce structured JSON output from the LLM,
        ensuring the response matches the expected LLMGenerationResponse structure.
        This makes parsing more reliable and eliminates the need for complex
        JSON repair logic.
        """
        return LLMGenerationResponse.model_json_schema()
    
    def _call_llm(self, prompt: str) -> str:
        """Make synchronous call to LLM with structured output.
        
        Uses Gemini's structured output feature to ensure the response
        conforms to the expected JSON schema, making parsing more reliable.
        """
        try:
            # Get JSON schema for structured output
            response_schema = self._get_response_schema()
            
            # Use structured output to enforce JSON schema compliance
            # This ensures the LLM returns valid JSON matching our Pydantic model
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=self.settings.GEMINI_TEMPERATURE,
                    # max_output_tokens=self.settings.GEMINI_MAX_OUTPUT_TOKENS, # This can break json response
                    top_p=self.settings.GEMINI_TOP_P,
                    top_k=self.settings.GEMINI_TOP_K,
                    response_mime_type="application/json",  # Force JSON output
                    response_schema=response_schema,  # Enforce schema compliance
                )
            )
            
            # Extract text from response
            # New API may return parsed data directly, or text
            # Check for parsed first (when using response_schema)
            if hasattr(response, 'parsed') and response.parsed is not None:
                # If parsed data is available, convert back to JSON string
                return json.dumps(response.parsed, default=str)
            # Check for text attribute (standard response)
            elif hasattr(response, 'text') and response.text:
                return response.text
            # Fallback: try to get text from candidates if available
            elif hasattr(response, 'candidates') and response.candidates:
                if len(response.candidates) > 0:
                    candidate = response.candidates[0]
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        if len(candidate.content.parts) > 0:
                            return candidate.content.parts[0].text
            # Final fallback
            return str(response.text) if hasattr(response, 'text') else str(response)
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            raise ValueError(f"Failed to call LLM: {str(e)}")
    
    def _parse_llm_response(self, response: str) -> LLMGenerationResponse:
        """Parse LLM JSON response with structured output validation"""
        # With structured output, response should be valid JSON, but we'll still handle edge cases
        json_str = response.strip()
        
        # Remove any markdown code blocks if present (fallback for edge cases)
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
            return LLMGenerationResponse.model_validate(data)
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
    
    def _validate_generation(
        self, 
        response: LLMGenerationResponse
    ) -> None:
        """Comprehensive validation of generated content"""
        # Use configured card size from settings
        card_size = self.settings.BINGO_CARD_SIZE
        expected_count = card_size * card_size
        
        # Count validation
        if len(response.tasks) != expected_count:
            raise ValidationError(
                f"Expected {expected_count} tasks, got {len(response.tasks)}"
            )
        
        # Duplicate detection - exact match
        tasks_text = [t.task.lower().strip() for t in response.tasks]
        if len(set(tasks_text)) != len(tasks_text):
            raise ValidationError("Duplicate tasks detected")
        
        # Near-duplicate detection using fuzzy matching
        for i, task1 in enumerate(response.tasks):
            for j, task2 in enumerate(response.tasks[i+1:], i+1):
                similarity = SequenceMatcher(
                    None, 
                    task1.task.lower(), 
                    task2.task.lower()
                ).ratio()
                avg_length = (len(task1.task) + len(task2.task)) / 2
                if similarity > 0.85 and avg_length > 20:
                    raise ValidationError(
                        f"Near-duplicate tasks detected: '{task1.task}' and '{task2.task}'"
                    )
        
        # Clue uniqueness
        clues = [t.clue.lower().strip() for t in response.tasks]
        if len(set(clues)) != len(clues):
            raise ValidationError("Duplicate clues detected")
        
        # Clue-to-task similarity check
        for task in response.tasks:
            clue_similarity = SequenceMatcher(
                None, 
                task.clue.lower(), 
                task.task.lower()
            ).ratio()
            if clue_similarity > 0.70:
                raise ValidationError(
                    f"Clue too similar to task: '{task.clue}' reveals '{task.task}'"
                )
        
        # Summary sentence count
        sentences = re.split(r'[.!?]+', response.summary)
        sentences = [s.strip() for s in sentences if s.strip()]
        if len(sentences) != 6:
            raise ValidationError(
                f"Summary must be exactly 6 sentences, got {len(sentences)}"
            )
        
        # Summary length validation
        if len(response.summary) < 300 or len(response.summary) > 1000:
            raise ValidationError(
                f"Summary length must be 300-1000 characters, got {len(response.summary)}"
            )
        
        # Completion criteria validation
        # measurable_keywords = [
        #     'at least', 'minimum', 'exactly', 'maximum', 'km', 'kilometers', 
        #     'miles', 'meters', 'minutes', 'seconds', 'hours', 'sets', 'reps', 
        #     'repetitions', 'kg', 'lbs', 'pounds', 'bodyweight', 'laps'
        # ]
        
        # for task in response.tasks:
        #     # Length check
        #     if not task.completion_criteria or len(task.completion_criteria) < 50:
        #         raise ValidationError(
        #             f"Completion criteria too short for task: {task.task}"
        #         )
        #     if len(task.completion_criteria) > 500:
        #         raise ValidationError(
        #             f"Completion criteria too long for task: {task.task}"
        #         )
            
        #     # Measurable conditions check
        #     criteria_lower = task.completion_criteria.lower()
        #     has_measurable = any(keyword in criteria_lower for keyword in measurable_keywords)
        #     has_numbers = bool(re.search(r'\d+', task.completion_criteria))
            
        #     if not (has_measurable and has_numbers):
        #         raise ValidationError(
        #             f"Completion criteria must include measurable conditions with numbers: {task.task}"
        #         )
        
        # Task diversity check
        # fitness_categories = {
        #     'cardio': ['run', 'jog', 'swim', 'cycle', 'cardio', 'aerobic', 'endurance'],
        #     'strength': ['lift', 'pull', 'push', 'squat', 'deadlift', 'strength', 'weight'],
        #     'flexibility': ['yoga', 'stretch', 'flexibility', 'mobility', 'plank', 'hold'],
        #     'endurance': ['endurance', 'long', 'extended', 'sustained'],
        #     'balance': ['balance', 'coordination', 'agility', 'stability']
        # }
        
        # category_counts = {cat: 0 for cat in fitness_categories.keys()}
        # for task in response.tasks:
        #     task_lower = task.task.lower()
        #     for category, keywords in fitness_categories.items():
        #         if any(keyword in task_lower for keyword in keywords):
        #             category_counts[category] += 1
        #             break
        
        # active_categories = sum(1 for count in category_counts.values() if count > 0)
        # if active_categories < 3:
        #     raise ValidationError(
        #         f"Tasks must span at least 3 fitness categories, found {active_categories}"
        #     )
        
        # # Check no single category dominates
        # max_category_ratio = max(category_counts.values()) / expected_count
        # if max_category_ratio > 0.40:
        #     raise ValidationError(
        #         f"Single category has {max_category_ratio*100:.1f}% of tasks, max allowed is 40%"
        #     )
    
    def _create_bingo_card(
        self, 
        response: LLMGenerationResponse, 
        request: TaskGenerationRequest
    ) -> BingoCard:
        """Convert LLM response to BingoCard domain model"""
        squares = []
        for idx, generated_task in enumerate(response.tasks):
            squares.append(BingoSquare(
                square_id=idx + 1,
                task=generated_task.task,
                clue=generated_task.clue,
                completion_criteria=generated_task.completion_criteria,
                is_completed=False,
                completed_at=None,
                points=10,  # Default points, can be customized
                visibility=VisibilityState.HIDDEN
            ))
        
        return BingoCard(
            user_id=request.user_id,
            month=request.month,
            squares=squares,
            total_points=0,
            summary=response.summary,
            created_at=datetime.utcnow(),
            generated_at=datetime.utcnow(),
            generation_metadata={
                "model": self.settings.GEMINI_MODEL,
                "temperature": self.settings.GEMINI_TEMPERATURE,
            },
            created_by="SportsAI",
            source_share_id=None
        )
    
    async def generate_bingo_card(
        self, 
        request: TaskGenerationRequest
    ) -> BingoCard:
        """Generate a complete bingo card using LLM"""
        start_time = datetime.utcnow()
        
        # Build prompt with user context
        prompt = self._build_prompt(request)
        
        # Call LLM with retry logic
        response_text = await self._call_llm_with_retry(prompt)
        
        # Parse and validate response
        parsed_response = self._parse_llm_response(response_text)
        
        # Validate quality
        self._validate_generation(parsed_response)
        
        # Convert to BingoCard model
        card = self._create_bingo_card(parsed_response, request)
        
        # Add generation time to metadata
        generation_time = (datetime.utcnow() - start_time).total_seconds()
        if card.generation_metadata:
            card.generation_metadata["generation_time_seconds"] = generation_time
        
        return card
