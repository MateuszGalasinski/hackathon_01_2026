# Product Requirements Document: LLM-Based Bingo Task Generation

## Document Metadata
- **Title:** LLM-Based Bingo Task Generation Feature
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Related Documents:** `hidden_gym_bingo.md` (main application PRD)

---

## 1. Executive Summary

This PRD defines the specifications for an LLM-powered bingo task generation feature that creates personalized fitness challenges for users. The feature leverages Large Language Models (LLMs) to generate diverse, engaging bingo tasks, along with clues, summaries, and completion criteria. This system prompt-driven approach ensures tasks are contextually relevant, appropriately challenging, and verifiable through automated activity matching.

**Key Metrics:**
- Task generation success rate: >95%
- Average time to generate complete bingo card: <30 seconds
- Task variety score: Tasks should cover at least 3 different fitness categories
- Completion criteria accuracy: >90% match rate when validating user activities

---

## 2. Problem Statement

### 2.1 Current State
Currently, the Hidden Gym Bingo application uses hardcoded or manually created bingo tasks. This approach:
- Lacks personalization for individual users
- Requires manual maintenance and updates
- Cannot adapt to user preferences, fitness levels, or goals
- Does not scale well as the user base grows
- Limits task variety and creativity

### 2.2 User Impact
- Users receive generic, non-personalized fitness challenges
- Limited task variety reduces engagement over time
- No adaptation to user's fitness level or preferences
- Users cannot benefit from AI-generated creative and diverse challenges

### 2.3 Business Impact
- Manual task creation is time-consuming and not scalable
- Generic tasks reduce user engagement and retention
- Missing opportunity to leverage AI for personalization
- Cannot dynamically adjust difficulty or variety based on user data

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
1. **Automated Task Generation**: Generate diverse, personalized bingo tasks using LLM without manual intervention
2. **Intelligent Clue Creation**: Create engaging clues that hint at tasks without revealing them completely
3. **Contextual Summaries**: Generate coherent summaries that highlight patterns and themes across generated tasks
4. **Verifiable Completion Criteria**: Produce clear, LLM-verifiable conditions for each task to enable automated activity matching

### 3.2 Success Metrics
- **Primary Metrics:**
  - Task generation API response time: <30 seconds (target: <15 seconds)
  - Task uniqueness: No duplicate tasks within the same bingo card
  - Clue quality: Clues should be distinct and helpful without being too revealing
  - Summary coherence: Summaries should accurately reflect task themes and patterns
  - Completion criteria precision: Criteria should enable >90% accurate activity matching

- **Secondary Metrics:**
  - Task diversity: Generated tasks should span multiple fitness categories (cardio, strength, flexibility, etc.)
  - User engagement: Increase in activity logging after LLM-generated cards vs. hardcoded cards
  - LLM API cost per card generation: Track and optimize

- **Success Definition:** 
  The feature is successful when:
  - 95%+ of bingo card generation requests complete successfully
  - Generated tasks are diverse, personalized, and engaging
  - Completion criteria enable accurate automated matching
  - Users show increased engagement with LLM-generated cards

### 3.3 Non-Goals
- Real-time task generation during user activity logging (generation happens at card creation)
- Multi-language support in initial version (English only)
- Task difficulty adjustment based on real-time user performance (static generation based on user profile)
- Integration with external fitness APIs for task suggestions
- User-editable task generation prompts

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Fitness Enthusiast**: Active gym-goer seeking variety and challenge
- **Casual Exerciser**: User looking for motivation and structure
- **Goal-Oriented User**: User with specific fitness goals (weight loss, strength, endurance)

### 4.2 User Stories
- As a user, I want my monthly bingo card to contain personalized tasks based on my fitness preferences so that challenges are relevant and achievable
- As a user, I want clues that help me understand what type of activity is needed without completely revealing the task, so that I can strategize my workouts
- As a user, I want a summary that highlights the themes of my monthly challenges, so that I understand the overall focus of my fitness journey
- As a system, I want completion criteria for each task so that I can automatically verify when a user's activity fulfills a task requirement

### 4.3 Key Use Cases

1. **Use Case 1: Monthly Bingo Card Generation**
   - **Scenario:** User requests a new bingo card for the current month
   - **Steps:**
     1. System receives request with user_id and month
     2. System retrieves user profile (fitness preferences, goals, historical data)
     3. System calls LLM generation API with system prompt and user context
     4. LLM generates tasks, clues, summary, and completion criteria
     5. System validates and stores generated bingo card
     6. System returns bingo card to user
   - **Expected Outcome:** User receives a personalized bingo card with hidden/clued tasks

2. **Use Case 2: Activity Matching Using Completion Criteria**
   - **Scenario:** User logs an activity and system needs to match it to bingo tasks
   - **Steps:**
     1. User submits activity description
     2. System retrieves completion criteria for all incomplete tasks
     3. System uses LLM to compare activity description against completion criteria
     4. LLM determines which tasks (if any) are fulfilled
     5. System marks matching tasks as complete
   - **Expected Outcome:** Activities are accurately matched to tasks using generated completion criteria

---

## 5. Requirements

### 5.1 Functional Requirements

**FR-1: System Prompt Definition**
- The system must include a comprehensive system prompt that describes:
  - The purpose of bingo task generation
  - Expected output format (tasks, clues, summary, completion criteria)
  - Guidelines for task variety, difficulty, and personalization
  - Constraints and requirements for task generation

**FR-2: Task Generation**
- The system must generate a specified number of bingo tasks (default: 25 for 5x5 grid, configurable)
- Each task must be:
  - Unique within the bingo card
  - Relevant to the user's fitness profile and preferences
  - Appropriately challenging based on user's fitness level
  - Clear and actionable
  - Categorized into fitness types (cardio, strength, flexibility, etc.)

**FR-3: Clue Generation**
- For each generated task, the system must generate a clue
- Clues must:
  - Hint at the task without fully revealing it
  - Be distinct from other clues on the same card
  - Provide enough information for users to strategize
  - Be engaging and motivating

**FR-4: Summary Generation**
- The system must generate a 6-sentence summary based on all generated tasks
- The summary must:
  - Identify patterns and themes across tasks (e.g., "cardio in multiple ways")
  - Explicitly mention when multiple tasks share the same category (e.g., "The user will do cardio in more than one way this month")
  - Highlight the variety of activities included
  - Provide context about the overall challenge focus
  - Be coherent and readable
  - Accurately reflect the generated tasks
  - Be exactly 6 sentences (not more, not less)

**FR-5: Completion Criteria Generation**
- For each generated task, the system must generate completion criteria
- Completion criteria must:
  - Be specific enough for LLM-based verification
  - Include measurable conditions (duration, distance, sets, reps, etc.)
  - Be unambiguous and verifiable
  - Enable accurate matching of user activities to tasks
  - Be stored with each task for later use in activity matching
  - Be written as clear, complete sentences or short paragraphs
  - Include important qualifiers (e.g., "without breaks", "consecutive", "in one session")
  - Define clear success conditions that can be evaluated from natural language activity descriptions

**FR-6: API Endpoint**
- The system must expose an API endpoint for bingo card generation
- Endpoint: `POST /api/bingo/generate`
- Request must include: user_id, month, optional parameters (card size, preferences)
- Response must include: tasks, clues, summary, completion criteria, metadata

**FR-7: Error Handling**
- The system must handle LLM API failures gracefully
- The system must validate LLM output format
- The system must provide fallback mechanisms if generation fails
- The system must log errors for debugging and monitoring

### 5.2 Non-Functional Requirements

**Performance:**
- Task generation API response time: <30 seconds (target: <15 seconds)
- LLM API call timeout: 60 seconds
- Support for concurrent generation requests (at least 10 simultaneous requests)

**Security:**
- API key for LLM service must be securely stored and not exposed
- User data in prompts must be sanitized to prevent prompt injection
- Generated content must be validated for safety and appropriateness

**Reliability:**
- 95%+ success rate for task generation
- Graceful degradation if LLM service is unavailable
- Retry logic for transient LLM API failures (max 3 retries with exponential backoff)

**Scalability:**
- System must handle generation for all users at month start (potential spike)
- Consider caching or pre-generation strategies for high-load scenarios

### 5.3 Technical Constraints
- Must use existing LLM integration (Google Gemini API based on current configuration)
- Must integrate with existing FastAPI backend architecture
- Must store generated data in existing MongoDB database structure
- Must comply with existing domain models (`BingoCard`, `BingoSquare`)
- Must work within existing configuration system (Pydantic settings)

---

## 6. Proposed Solution

### 6.1 Solution Overview

The solution implements an LLM-powered bingo generation service that:
1. Uses a carefully crafted system prompt to guide task generation
2. Generates tasks, clues, summaries, and completion criteria in a single LLM call
3. Validates and structures the LLM output
4. Stores the generated content in the database
5. Provides completion criteria for later use in activity matching

### 6.2 Key Features

**Feature 1: System Prompt Engine**
- Maintains a comprehensive system prompt template
- Injects user context (preferences, fitness level, goals) into the prompt
- Ensures consistent, high-quality task generation

**Feature 2: Structured LLM Output**
- Defines clear JSON schema for LLM response
- Includes tasks, clues, summary, and completion criteria in structured format
- Enables reliable parsing and validation

**Feature 3: Completion Criteria Format**
- Standardized format for completion criteria
- Enables LLM-based activity matching
- Includes all necessary conditions for verification

**Feature 4: Validation & Quality Checks**
- Validates task uniqueness
- Checks clue distinctness
- Verifies summary coherence
- Ensures completion criteria completeness

### 6.3 User Experience Flow

1. **Card Generation Request:**
   - User or system triggers bingo card generation for a month
   - System retrieves user profile and preferences
   - System calls LLM generation service
   - Generated content is validated and stored
   - User receives bingo card with hidden/clued tasks

2. **Activity Matching (Future Use):**
   - User logs an activity
   - System retrieves completion criteria for incomplete tasks
   - LLM compares activity against completion criteria
   - Matching tasks are marked complete

### 6.4 Technical Approach

**Architecture:**
- New service module: `app/services/bingo_generation.py`
- LLM integration: Google Gemini API (existing configuration)
- Prompt management: Template-based system prompts
- Output parsing: JSON schema validation using Pydantic

**Key Technical Decisions:**
1. **Single LLM Call Approach**: Generate all components (tasks, clues, summary, criteria) in one LLM call for efficiency and consistency
2. **Structured JSON Output**: Use JSON schema to ensure reliable parsing
3. **Template-Based Prompts**: Maintain system prompts as templates for easy updates
4. **Validation Layer**: Implement validation before storing to ensure quality

**Integration Points:**
- FastAPI endpoint in `app/api/endpoints/bingo.py`
- Domain models in `app/domain/models.py`
- Database operations in `app/core/database.py`
- Configuration in `app/core/config.py`

### 6.5 Detailed Technical Implementation

#### 6.5.1 Service Module Structure

**File: `app/services/bingo_generation.py`**

```python
from typing import List, Dict, Optional
from pydantic import BaseModel, ValidationError
import google.generativeai as genai
from app.core.config import get_settings
from app.domain.models import BingoCard, BingoSquare, VisibilityState
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class TaskGenerationRequest(BaseModel):
    user_id: str
    month: str
    card_size: int = 5
    user_profile: Optional[Dict] = None

class GeneratedTask(BaseModel):
    task: str
    clue: str
    completion_criteria: str

class LLMGenerationResponse(BaseModel):
    tasks: List[GeneratedTask]
    summary: str

class BingoGenerationService:
    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL or "gemini-pro")
        self.system_prompt_template = self._load_system_prompt()
    
    async def generate_bingo_card(
        self, 
        request: TaskGenerationRequest
    ) -> BingoCard:
        """Generate a complete bingo card using LLM"""
        # Build prompt with user context
        prompt = self._build_prompt(request)
        
        # Call LLM with retry logic
        response = await self._call_llm_with_retry(prompt)
        
        # Parse and validate response
        parsed_response = self._parse_llm_response(response)
        
        # Validate quality
        self._validate_generation(parsed_response, request.card_size)
        
        # Convert to BingoCard model
        return self._create_bingo_card(parsed_response, request)
    
    def _build_prompt(self, request: TaskGenerationRequest) -> str:
        """Build the complete prompt with system instructions and user context"""
        # Implementation details...
        pass
    
    async def _call_llm_with_retry(
        self, 
        prompt: str, 
        max_retries: int = 3
    ) -> str:
        """Call LLM API with exponential backoff retry logic"""
        # Implementation details...
        pass
    
    def _parse_llm_response(self, response: str) -> LLMGenerationResponse:
        """Parse LLM JSON response and validate structure"""
        # Implementation details...
        pass
    
    def _validate_generation(
        self, 
        response: LLMGenerationResponse, 
        card_size: int
    ) -> None:
        """Validate generated content quality"""
        # Check task count
        # Check for duplicates
        # Validate summary length
        # Validate completion criteria
        pass
    
    def _create_bingo_card(
        self, 
        response: LLMGenerationResponse, 
        request: TaskGenerationRequest
    ) -> BingoCard:
        """Convert LLM response to BingoCard domain model"""
        # Implementation details...
        pass
```

#### 6.5.2 Configuration Updates

**File: `app/core/config.py` (additions)**

```python
class Settings(BaseSettings):
    # Existing settings...
    GOOGLE_API_KEY: str = ""
    MONGODB_URL: str = "mongodb://admin:password@localhost:27017/?authSource=admin"
    MONGODB_DATABASE_NAME: str = "hidden_gym_bingo"
    
    # New LLM generation settings
    GEMINI_MODEL: str = "gemini-pro"  # or "gemini-1.5-pro", "gemini-1.5-flash"
    GEMINI_TEMPERATURE: float = 0.7
    GEMINI_MAX_OUTPUT_TOKENS: int = 2048
    GEMINI_TOP_P: float = 0.95
    GEMINI_TOP_K: int = 40
    LLM_TIMEOUT_SECONDS: int = 60
    LLM_MAX_RETRIES: int = 3
    BINGO_CARD_SIZE: int = 5
```

#### 6.5.3 API Endpoint Implementation

**File: `app/api/endpoints/bingo.py` (additions)**

```python
from app.services.bingo_generation import BingoGenerationService, TaskGenerationRequest

router = APIRouter()
generation_service = BingoGenerationService()

@router.post("/api/bingo/generate", response_model=BingoCard)
async def generate_bingo_card(request: TaskGenerationRequest):
    """Generate a new bingo card using LLM"""
    try:
        card = await generation_service.generate_bingo_card(request)
        # Save to database
        await save_bingo_card(card)
        return card
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=f"Invalid generation: {str(e)}")
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Bingo card generation failed")
```

#### 6.5.4 Database Schema Updates

**MongoDB Document Structure:**

```python
{
    "_id": ObjectId("..."),
    "user_id": "user123",
    "month": "2026-01",
    "squares": [
        {
            "square_id": 1,
            "task": "Run 5km without breaks",
            "clue": "Endurance cardio challenge",
            "completion_criteria": "The user must complete a continuous run...",
            "is_completed": False,
            "completed_at": None,
            "points": 15,
            "visibility": "HIDDEN"
        },
        # ... more squares
    ],
    "summary": "This month's bingo card offers... [6 sentences]",
    "total_points": 0,
    "created_at": ISODate("2026-01-23T10:00:00Z"),
    "generated_at": ISODate("2026-01-23T10:00:00Z"),
    "generation_metadata": {
        "model": "gemini-pro",
        "temperature": 0.7,
        "generation_time_seconds": 12.5
    }
}
```

#### 6.5.5 Error Handling and Retry Logic

**Implementation Pattern:**

```python
async def _call_llm_with_retry(
    self, 
    prompt: str, 
    max_retries: int = 3
) -> str:
    """Call LLM with exponential backoff"""
    import asyncio
    import time
    
    for attempt in range(max_retries):
        try:
            response = await asyncio.wait_for(
                self._call_llm(prompt),
                timeout=self.settings.LLM_TIMEOUT_SECONDS
            )
            return response
        except asyncio.TimeoutError:
            logger.warning(f"LLM timeout on attempt {attempt + 1}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                await asyncio.sleep(wait_time)
            else:
                raise TimeoutError("LLM generation timed out after retries")
        except Exception as e:
            logger.error(f"LLM error on attempt {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                await asyncio.sleep(wait_time)
            else:
                raise
```

#### 6.5.6 Validation Implementation

**Validation Functions:**

```python
def _validate_generation(
    self, 
    response: LLMGenerationResponse, 
    card_size: int
) -> None:
    """Comprehensive validation of generated content"""
    expected_count = card_size * card_size
    
    # Count validation
    if len(response.tasks) != expected_count:
        raise ValidationError(f"Expected {expected_count} tasks, got {len(response.tasks)}")
    
    # Duplicate detection - exact match
    tasks_text = [t.task.lower().strip() for t in response.tasks]
    if len(set(tasks_text)) != len(tasks_text):
        raise ValidationError("Duplicate tasks detected")
    
    # Near-duplicate detection using fuzzy matching
    from difflib import SequenceMatcher
    for i, task1 in enumerate(response.tasks):
        for j, task2 in enumerate(response.tasks[i+1:], i+1):
            similarity = SequenceMatcher(None, task1.task.lower(), task2.task.lower()).ratio()
            avg_length = (len(task1.task) + len(task2.task)) / 2
            if similarity > 0.85 and avg_length > 20:
                raise ValidationError(f"Near-duplicate tasks detected: '{task1.task}' and '{task2.task}'")
    
    # Clue uniqueness
    clues = [t.clue.lower().strip() for t in response.tasks]
    if len(set(clues)) != len(clues):
        raise ValidationError("Duplicate clues detected")
    
    # Clue-to-task similarity check
    for task in response.tasks:
        clue_similarity = SequenceMatcher(None, task.clue.lower(), task.task.lower()).ratio()
        if clue_similarity > 0.70:
            raise ValidationError(f"Clue too similar to task: '{task.clue}' reveals '{task.task}'")
    
    # Summary sentence count
    import re
    sentences = re.split(r'[.!?]+', response.summary)
    sentences = [s.strip() for s in sentences if s.strip()]
    if len(sentences) != 6:
        raise ValidationError(f"Summary must be exactly 6 sentences, got {len(sentences)}")
    
    # Summary length validation
    if len(response.summary) < 300 or len(response.summary) > 1000:
        raise ValidationError(f"Summary length must be 300-1000 characters, got {len(response.summary)}")
    
    # Completion criteria validation
    measurable_keywords = [
        'at least', 'minimum', 'exactly', 'maximum', 'km', 'kilometers', 
        'miles', 'meters', 'minutes', 'seconds', 'hours', 'sets', 'reps', 
        'repetitions', 'kg', 'lbs', 'pounds', 'bodyweight', 'laps'
    ]
    
    for task in response.tasks:
        # Length check
        if not task.completion_criteria or len(task.completion_criteria) < 50:
            raise ValidationError(f"Completion criteria too short for task: {task.task}")
        if len(task.completion_criteria) > 500:
            raise ValidationError(f"Completion criteria too long for task: {task.task}")
        
        # Measurable conditions check
        criteria_lower = task.completion_criteria.lower()
        has_measurable = any(keyword in criteria_lower for keyword in measurable_keywords)
        has_numbers = bool(re.search(r'\d+', task.completion_criteria))
        
        if not (has_measurable and has_numbers):
            raise ValidationError(
                f"Completion criteria must include measurable conditions with numbers: {task.task}"
            )
        
        # Check for actionable verbs
        action_verbs = ['complete', 'perform', 'do', 'run', 'swim', 'cycle', 'hold', 'lift']
        if not any(verb in criteria_lower for verb in action_verbs):
            logger.warning(f"Completion criteria may lack clear action: {task.task}")
    
    # Task diversity check
    fitness_categories = {
        'cardio': ['run', 'jog', 'swim', 'cycle', 'cardio', 'aerobic', 'endurance'],
        'strength': ['lift', 'pull', 'push', 'squat', 'deadlift', 'strength', 'weight'],
        'flexibility': ['yoga', 'stretch', 'flexibility', 'mobility', 'plank', 'hold'],
        'endurance': ['endurance', 'long', 'extended', 'sustained'],
        'balance': ['balance', 'coordination', 'agility', 'stability']
    }
    
    category_counts = {cat: 0 for cat in fitness_categories.keys()}
    for task in response.tasks:
        task_lower = task.task.lower()
        for category, keywords in fitness_categories.items():
            if any(keyword in task_lower for keyword in keywords):
                category_counts[category] += 1
                break
    
    active_categories = sum(1 for count in category_counts.values() if count > 0)
    if active_categories < 3:
        raise ValidationError(
            f"Tasks must span at least 3 fitness categories, found {active_categories}"
        )
    
    # Check no single category dominates
    max_category_ratio = max(category_counts.values()) / expected_count
    if max_category_ratio > 0.40:
        raise ValidationError(
            f"Single category has {max_category_ratio*100:.1f}% of tasks, max allowed is 40%"
        )
```

#### 6.5.7 Async Processing Considerations

**For High-Load Scenarios:**

```python
# Option 1: Background task queue (using Celery or similar)
@router.post("/api/bingo/generate/async")
async def generate_bingo_card_async(request: TaskGenerationRequest):
    """Generate bingo card asynchronously"""
    task_id = await queue_generation_task(request)
    return {"task_id": task_id, "status": "processing"}

@router.get("/api/bingo/generate/status/{task_id}")
async def get_generation_status(task_id: str):
    """Check generation status"""
    status = await get_task_status(task_id)
    return status

# Option 2: FastAPI BackgroundTasks
from fastapi import BackgroundTasks

@router.post("/api/bingo/generate")
async def generate_bingo_card(
    request: TaskGenerationRequest,
    background_tasks: BackgroundTasks
):
    """Generate with background processing"""
    card = await generation_service.generate_bingo_card(request)
    background_tasks.add_task(save_bingo_card, card)
    return card
```

---

## 7. Design & User Interface

### 7.1 Design Principles
- Generated content should be engaging and motivating
- Tasks should feel personalized and relevant
- Clues should balance mystery and helpfulness
- Summaries should provide clear context

### 7.2 API Design

**Endpoint: `POST /api/bingo/generate`**

**Request Body:**
```json
{
  "user_id": "user123",
  "month": "2026-01",
  "card_size": 5,
  "preferences": {
    "fitness_level": "intermediate",
    "goals": ["cardio", "strength"],
    "constraints": ["no running", "gym access"]
  }
}
```

**Response Body:**
```json
{
  "card_id": "card123",
  "user_id": "user123",
  "month": "2026-01",
  "squares": [
    {
      "square_id": 1,
      "task": "Run 5km without breaks",
      "clue": "Endurance cardio challenge",
      "completion_criteria": "User must complete a continuous run of at least 5 kilometers without stopping or walking breaks. The activity must be logged as running/jogging with distance >= 5km and no breaks indicated.",
      "points": 15,
      "visibility": "HIDDEN"
    }
  ],
  "summary": "This month's bingo card focuses on diverse cardio activities...",
  "generated_at": "2026-01-23T10:00:00Z"
}
```

---

## 8. Data & API Requirements

### 8.1 Data Model Updates

**BingoSquare Model Enhancement:**
- Add `completion_criteria` field (string): LLM-verifiable conditions for task completion
  - Format: Free-form text describing specific, measurable conditions
  - Purpose: Used by activity matching LLM to verify if user activities fulfill tasks
  - Example: "The user must complete a continuous run of at least 5 kilometers without stopping, walking, or taking breaks. The activity must be logged as running or jogging with a distance of 5km or greater, and the description must indicate no breaks were taken during the run."
- Existing fields remain: `task`, `clue`, `is_completed`, `points`, `visibility`

**BingoCard Model Enhancement:**
- Add `summary` field (string, optional): Generated 6-sentence summary
  - Format: Exactly 6 sentences describing patterns and themes
  - Purpose: Provides users with context about their monthly challenges
- Add `generated_at` field (datetime): Timestamp of generation
- Add `generation_metadata` field (dict, optional): LLM model used, generation parameters

### 8.1.1 Completion Criteria Format and Usage

**Format Specification:**
- Completion criteria are stored as free-form text strings
- Each criteria should be a complete, self-contained description
- Criteria should be written in a way that enables LLM evaluation

**Usage in Activity Matching:**
When a user logs an activity, the system will:
1. Retrieve completion criteria for all incomplete tasks
2. Use an LLM to compare the activity description against each criteria
3. The LLM evaluates: "Does this activity description fulfill the completion criteria?"
4. Tasks with matching criteria are marked as complete

**Example Matching Scenario:**
- Task: "Run 5km without breaks"
- Completion Criteria: "The user must complete a continuous run of at least 5 kilometers without stopping, walking, or taking breaks. The activity must be logged as running or jogging with a distance of 5km or greater, and the description must indicate no breaks were taken during the run."
- User Activity: "I ran 5.2km on the treadmill today, didn't stop once!"
- LLM Evaluation: ✅ MATCH (activity fulfills all criteria)

**Quality Requirements:**
- Criteria must be specific enough to avoid false positives
- Criteria must be flexible enough to handle various phrasings of the same activity
- Criteria should include all necessary qualifiers (duration, distance, breaks, etc.)
- Criteria should be unambiguous to ensure consistent LLM evaluation

### 8.2 API Requirements

**New Endpoint: `POST /api/bingo/generate`**
- **Purpose:** Generate a new bingo card using LLM
- **Authentication:** User-based (user_id in request)
- **Request Format:** JSON with user_id, month, optional preferences
- **Response Format:** Complete BingoCard with generated content
- **Error Responses:**
  - 400: Invalid request parameters
  - 500: LLM generation failure
  - 503: LLM service unavailable

**Integration with Existing Endpoint:**
- `GET /api/users/{user_id}/bingo/{month}` should trigger generation if card doesn't exist
- Generation should be automatic on first access

### 8.3 Data Storage

**MongoDB Collections:**
- `bingo_cards`: Store generated cards with new fields (summary, completion_criteria per square)
- No new collections required
- Index on `user_id` and `month` for efficient retrieval

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

**Edge Case 1: LLM Returns Invalid Format**
- **Description:** LLM response doesn't match expected JSON schema
- **Handling:** 
  - Log the invalid response
  - Retry generation (max 3 attempts)
  - If all retries fail, return error with fallback message

**Edge Case 2: Duplicate Tasks Generated**
- **Description:** LLM generates identical or very similar tasks
- **Handling:**
  - Validation layer detects duplicates
  - Request regeneration for duplicate tasks only
  - If regeneration fails, use first occurrence and log warning

**Edge Case 3: LLM Service Timeout**
- **Description:** LLM API call exceeds timeout (60 seconds)
- **Handling:**
  - Implement timeout handling
  - Retry with exponential backoff
  - Return 503 if service unavailable after retries

**Edge Case 4: Insufficient User Context**
- **Description:** User profile missing required information for personalization
- **Handling:**
  - Use default preferences
  - Generate generic but still diverse tasks
  - Log warning for missing context

**Edge Case 5: Completion Criteria Too Vague**
- **Description:** Generated completion criteria are ambiguous
- **Handling:**
  - Validation checks for criteria specificity
  - Request regeneration if criteria are too vague
  - Minimum requirements: must include measurable conditions

**Edge Case 6: LLM Returns Malformed JSON**
- **Description:** LLM response is not valid JSON or doesn't match expected schema
- **Handling:**
  - Attempt JSON repair using heuristics (remove trailing commas, fix quotes)
  - If repair fails, log the malformed response
  - Retry generation with more explicit JSON format instructions
  - If all retries fail, return error with diagnostic information

**Edge Case 7: Tasks Too Similar (Near-Duplicates)**
- **Description:** Tasks are technically different but essentially the same (e.g., "Run 5km" vs "Run 5 kilometers")
- **Handling:**
  - Implement fuzzy matching algorithm (Levenshtein distance, semantic similarity)
  - Flag tasks with similarity >85% as potential duplicates
  - Request regeneration for similar tasks
  - Use semantic similarity checking if available

**Edge Case 8: Summary Sentence Count Incorrect**
- **Description:** Summary has more or fewer than 6 sentences
- **Handling:**
  - Count sentences using period/exclamation/question mark detection
  - If <6 sentences: Request regeneration with explicit instruction
  - If >6 sentences: Attempt to split or merge sentences intelligently
  - If adjustment fails, request regeneration

**Edge Case 9: Completion Criteria Missing Key Information**
- **Description:** Completion criteria don't include measurable conditions (no numbers, durations, distances)
- **Handling:**
  - Validate for presence of measurable keywords (km, minutes, sets, reps, etc.)
  - Check for numeric values in criteria
  - Request regeneration if criteria lack measurable elements
  - Log warning for review if criteria are borderline

**Edge Case 10: User Profile Missing Critical Information**
- **Description:** User profile lacks fitness level, goals, or preferences
- **Handling:**
  - Use default values: INTERMEDIATE level, general fitness goals
  - Generate generic but still diverse tasks
  - Log warning for missing profile data
  - Consider prompting user to complete profile

**Edge Case 11: LLM Generates Inappropriate or Unsafe Content**
- **Description:** Generated tasks contain unsafe exercises or inappropriate content
- **Handling:**
  - Implement content filtering (keyword blacklist for dangerous exercises)
  - Validate against safety guidelines
  - Request regeneration if unsafe content detected
  - Log and flag for manual review

**Edge Case 12: Card Size Mismatch**
- **Description:** Generated task count doesn't match requested card size
- **Handling:**
  - Validate task count equals card_size²
  - If too few: Request additional tasks
  - If too many: Truncate to required count (log warning)
  - Prefer regeneration over truncation

**Edge Case 13: Clue Reveals Too Much Information**
- **Description:** Clue is too specific and essentially reveals the task
- **Handling:**
  - Implement clue-to-task similarity check
  - Flag clues with >70% similarity to task text
  - Request regeneration for overly revealing clues
  - Provide examples of good vs. bad clues in prompt

**Edge Case 14: Summary Doesn't Reflect Actual Tasks**
- **Description:** Summary mentions activities or patterns not present in generated tasks
- **Handling:**
  - Cross-reference summary content with actual tasks
  - Check for mentioned categories that don't exist in tasks
  - Request regeneration if summary is inaccurate
  - Consider using LLM to verify summary accuracy

**Edge Case 15: Concurrent Generation Requests**
- **Description:** Multiple users request generation simultaneously, causing rate limiting
- **Handling:**
  - Implement request queuing system
  - Add rate limiting per user (max 1 generation per minute)
  - Use connection pooling for LLM API
  - Return cached result if same user/month requested within short timeframe

**Edge Case 16: LLM API Cost Exceeds Budget**
- **Description:** Generation costs exceed allocated budget threshold
- **Handling:**
  - Monitor API costs in real-time
  - Implement circuit breaker pattern
  - Fall back to template-based generation if budget exceeded
  - Alert administrators immediately

**Edge Case 17: Tasks Don't Match User Constraints**
- **Description:** Generated tasks violate user-specified constraints (e.g., "no running" but running task generated)
- **Handling:**
  - Validate tasks against user constraints
  - Check for constraint violations in generated content
  - Request regeneration with stronger constraint emphasis
  - Log constraint violations for prompt improvement

**Edge Case 18: Completion Criteria Too Restrictive**
- **Description:** Completion criteria are so specific that legitimate activities won't match
- **Handling:**
  - Test criteria with sample activity descriptions
  - Flag criteria with excessive specificity
  - Request regeneration for overly restrictive criteria
  - Balance specificity with flexibility

### 9.2 Error Scenarios

**Error Scenario 1: LLM API Rate Limiting**
- **User Message:** "Bingo card generation is temporarily unavailable. Please try again in a few minutes."
- **Recovery:** Implement rate limiting detection, queue requests, or return cached cards if available

**Error Scenario 2: LLM API Key Invalid/Expired**
- **User Message:** "Service configuration error. Please contact support."
- **Recovery:** Alert administrators, log error, prevent further requests until resolved

**Error Scenario 3: Generation Timeout**
- **User Message:** "Generation is taking longer than expected. Please try again."
- **Recovery:** Implement async generation with status polling, or return partial results

### 9.3 Validation Rules

**Input Validation:**
- `user_id`: Required, non-empty string, max 100 characters, alphanumeric and underscores only
- `month`: Required, format "YYYY-MM", valid month (01-12), year >= 2020
- `card_size`: Optional, integer between 3 and 7 (default: 5), must be odd number for traditional bingo
- `preferences`: Optional, valid JSON object, max nesting depth 3, max size 10KB
- `user_profile.fitness_level`: If provided, must be one of: BEGINNER, INTERMEDIATE, ADVANCED
- `user_profile.goals`: If provided, must be array of strings, max 10 items, each max 50 chars
- `user_profile.constraints`: If provided, must be array of strings, max 20 items, each max 200 chars

**Output Validation - Task Level:**
- Number of tasks matches card_size² exactly
- All tasks are non-empty strings, min 10 characters, max 200 characters
- Tasks must be actionable (contain verbs like "complete", "run", "do", "perform")
- Tasks must be specific (include measurable elements: distance, duration, reps, sets, etc.)
- No duplicate tasks (exact match check)
- No near-duplicate tasks (fuzzy match: Levenshtein distance < 15% of average task length)
- Tasks must not violate user constraints (if provided)
- Tasks must be appropriate for user's fitness level (if provided)
- Tasks must be achievable within a month timeframe

**Output Validation - Clue Level:**
- All clues are non-empty strings, min 3 characters, max 50 characters
- Clues must be distinct (no exact duplicates)
- Clues must not be too similar to tasks (similarity < 70% using fuzzy matching)
- Clues should hint at task without revealing it completely
- Clues must be engaging and motivating (not generic like "exercise" or "workout")
- Clue length should be appropriate (typically 2-5 words or short phrase)

**Output Validation - Summary Level:**
- Summary is exactly 6 sentences (counted by sentence-ending punctuation: . ! ?)
- Summary must be between 300 and 1000 characters total
- Each sentence must be between 20 and 200 characters
- Summary must mention at least 3 different fitness categories present in tasks
- Summary must accurately reflect the generated tasks (no false claims)
- Summary must identify patterns (e.g., "cardio in multiple ways" if multiple cardio tasks)
- Summary must be coherent and grammatically correct
- Summary must be motivating and engaging

**Output Validation - Completion Criteria Level:**
- All completion criteria are non-empty strings, min 50 characters, max 500 characters
- Completion criteria must contain at least one measurable condition:
  - Distance: "km", "miles", "meters", "laps"
  - Duration: "minutes", "seconds", "hours"
  - Repetitions: "reps", "repetitions", "sets"
  - Weight: "kg", "lbs", "bodyweight"
  - Count: numeric values with units
- Completion criteria must be specific enough for LLM evaluation
- Completion criteria must include success conditions (what constitutes completion)
- Completion criteria should include important qualifiers (e.g., "without breaks", "consecutive")
- Completion criteria must be unambiguous (no contradictory requirements)
- Completion criteria should be flexible enough to handle various phrasings of same activity

**Output Validation - Overall Quality:**
- Task diversity: Tasks must span at least 3 different fitness categories:
  - Cardio (running, cycling, swimming, etc.)
  - Strength (weight lifting, bodyweight, resistance)
  - Flexibility (yoga, stretching, mobility)
  - Endurance (long-duration activities)
  - Balance/Coordination (balance exercises, agility)
- No more than 40% of tasks should be from the same category
- Tasks should vary in difficulty and duration
- All components (tasks, clues, summary, criteria) must be in valid format
- JSON structure must be valid and parseable
- All required fields must be present

**Validation Failure Handling:**
- If validation fails, log specific failure reason
- Attempt automatic correction for minor issues (e.g., extra whitespace, trailing commas)
- For critical failures, request regeneration from LLM
- Maximum 3 regeneration attempts before returning error
- Return detailed error message indicating which validation rule failed

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- Existing FastAPI backend infrastructure
- Domain models (`BingoCard`, `BingoSquare`)
- Database connection and configuration
- User profile/preference system

**External:**
- Google Gemini API (LLM service)
- Internet connectivity for API calls
- API key management and security

**Technical:**
- `google-generativeai` Python SDK
- Pydantic for data validation
- JSON schema validation library
- Async/await support for non-blocking API calls

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| LLM API downtime | High | Medium | Implement retry logic, fallback to cached/default tasks, async generation with status polling |
| LLM response quality inconsistency | High | Medium | Implement validation layer, retry on low-quality output, maintain quality thresholds |
| High API costs | Medium | Low | Monitor usage, implement caching, optimize prompt length, consider batch generation |
| Prompt injection attacks | High | Low | Sanitize user input, validate all inputs, use parameterized prompts |
| Generation timeout | Medium | Medium | Implement async generation, increase timeout, optimize prompts for faster responses |
| Completion criteria ambiguity | High | Medium | Validation rules for criteria specificity, test with sample activities, refine prompts |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

**Phase 1: Core Generation Service (Week 1-2)**
- Implement system prompt template
- Create LLM generation service module
- Implement basic task, clue, summary, and criteria generation
- Create API endpoint
- Basic error handling

**Phase 2: Validation & Quality (Week 2-3)**
- Implement output validation
- Add duplicate detection
- Implement quality checks for completion criteria
- Add retry logic for failed generations

**Phase 3: Integration & Testing (Week 3-4)**
- Integrate with existing bingo card endpoint
- Update domain models
- Database migration for new fields
- Unit and integration tests
- End-to-end testing

**Phase 4: Optimization & Monitoring (Week 4)**
- Performance optimization
- Add monitoring and logging
- Cost tracking
- Documentation

### 11.2 Timeline
- **Start Date:** 2026-01-23
- **Target Launch:** 2026-02-20 (4 weeks)
- **Key Milestones:**
  - Week 1: System prompt and basic generation
  - Week 2: Validation and quality checks
  - Week 3: Integration and testing
  - Week 4: Optimization and launch

### 11.3 Resource Requirements
- **Team:** 
  - 1 Backend Developer (full-time)
  - 1 QA Engineer (part-time, weeks 3-4)
- **Budget:** 
  - LLM API costs (estimate: $X per 1000 generations)
  - Development time
- **Infrastructure:** 
  - Existing FastAPI backend
  - Google Gemini API access
  - MongoDB database (existing)

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- Test prompt generation with various user contexts
- Test JSON parsing and validation
- Test duplicate detection logic
- Test completion criteria validation

**Integration Testing:**
- Test LLM API integration (with mocked responses for CI/CD)
- Test database storage of generated cards
- Test API endpoint with various inputs
- Test error handling and retry logic

**End-to-End Testing:**
- Generate complete bingo card for test user
- Verify all components (tasks, clues, summary, criteria) are present
- Test activity matching using generated completion criteria
- Test error scenarios (API failures, timeouts)

**User Acceptance Testing (UAT):**
- Generate cards for real users with various profiles
- Validate task quality and personalization
- Test clue helpfulness and summary accuracy
- Verify completion criteria enable accurate matching

### 12.2 Test Scenarios

**Test Scenario 1: Successful Generation**
- Input: Valid user_id, month, preferences
- Expected: Complete bingo card with all components generated
- Validation: All fields populated, no duplicates, criteria are specific

**Test Scenario 2: LLM API Failure**
- Input: Valid request but LLM API returns error
- Expected: Retry logic activates, fallback or error message
- Validation: System handles gracefully, user receives appropriate message

**Test Scenario 3: Duplicate Task Detection**
- Input: LLM generates duplicate tasks
- Expected: Validation detects duplicates, requests regeneration
- Validation: Final card has no duplicates

**Test Scenario 4: Completion Criteria Verification**
- Input: Generated completion criteria
- Expected: Criteria can be used to accurately match sample activities
- Validation: Test matching with various activity descriptions

### 12.3 Performance Testing
- Load test: 100 concurrent generation requests
- Measure: Response time, success rate, API costs
- Target: <30s response time, >95% success rate

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy
- **Initial Release:** Feature flag enabled for internal testing
- **Beta Testing:** Enable for 10% of users for 1 week
- **Gradual Rollout:** Increase to 50% then 100% over 2 weeks
- **Monitoring:** Close monitoring of generation success rates and user feedback

### 13.2 Rollout Phases

**Phase 1: Internal Testing (Week 1)**
- Team members only
- Validate core functionality
- Fix critical issues

**Phase 2: Beta (10% users, Week 2)**
- Select diverse user profiles
- Monitor generation quality
- Collect feedback

**Phase 3: Gradual Rollout (Weeks 3-4)**
- 50% of users
- Monitor performance and costs
- 100% of users

### 13.3 Rollback Plan
- **Conditions for Rollback:**
  - Generation success rate <90%
  - Critical bugs affecting user experience
  - LLM API costs exceed budget significantly
- **Rollback Procedure:**
  - Disable feature flag
  - Revert to previous generation method (if exists) or manual fallback
  - Notify users if necessary
  - Investigate and fix issues

---

## 14. Monitoring & Analytics

### 14.1 Key Metrics to Track

**Generation Metrics:**
- Generation success rate (target: >95%)
- Average generation time (target: <30s)
- LLM API call count and costs
- Error rates by error type

**Quality Metrics:**
- Task uniqueness rate (should be 100%)
- Completion criteria specificity score
- User engagement with generated cards vs. previous method
- Activity matching accuracy using completion criteria

**Performance Metrics:**
- API endpoint response times
- LLM API latency
- Database write performance
- Concurrent request handling

### 14.2 Monitoring & Alerts

**Monitoring:**
- Real-time dashboard for generation metrics
- Error rate alerts (threshold: >5% errors)
- LLM API latency monitoring
- Cost tracking and budget alerts

**Alerts:**
- Generation success rate drops below 90%
- Average generation time exceeds 45 seconds
- LLM API errors exceed 10% of requests
- Daily API costs exceed budget threshold

### 14.3 Post-Launch Analysis
- Weekly review of generation quality metrics
- User feedback collection and analysis
- Cost optimization opportunities
- Prompt refinement based on results
- Monthly review of overall feature performance

---

## 15. Open Questions & Decisions Needed

1. **System Prompt Details:** What specific guidelines should be included in the system prompt? (Needs decision from product/engineering)
2. **Completion Criteria Format:** Should completion criteria be structured (JSON) or free-form text? (Needs decision from engineering)
3. **Fallback Strategy:** What should happen if LLM generation fails after all retries? (Needs decision from product)
4. **Caching Strategy:** Should we cache generated cards or always generate fresh? (Needs decision from engineering)
5. **Cost Management:** What is the acceptable cost per card generation? (Needs decision from business)

---

## 16. Alternatives Considered

### 16.1 Template-Based Generation
- **Description:** Use predefined task templates and fill in variables
- **Pros:** Predictable, fast, no LLM costs
- **Cons:** Limited variety, no true personalization, requires manual template creation
- **Why Not Chosen:** Doesn't meet requirement for AI-powered, personalized generation

### 16.2 Rule-Based Generation
- **Description:** Use if-then rules to generate tasks based on user profile
- **Pros:** Fast, deterministic, no API costs
- **Cons:** Limited creativity, difficult to maintain complex rules, no natural language clues
- **Why Not Chosen:** Cannot generate natural language clues and summaries, limited flexibility

### 16.3 Hybrid Approach (LLM + Templates)
- **Description:** Use LLM for some components (summary, clues) and templates for tasks
- **Pros:** Lower costs, faster generation, some personalization
- **Cons:** Less creative tasks, still requires template maintenance
- **Why Not Chosen:** Full LLM generation provides better personalization and creativity

---

## 17. Appendices

### 17.1 Glossary
- **System Prompt:** The instructions given to the LLM that define how to generate tasks, clues, summaries, and completion criteria
- **Completion Criteria:** Specific, measurable conditions that define when a task is considered complete, used for LLM-based activity matching
- **Clue:** A hint about a bingo task that provides partial information without fully revealing the task
- **Summary:** A 6-sentence overview that identifies patterns and themes across all generated tasks

### 17.2 References
- `hidden_gym_bingo.md` - Main application PRD
- Google Gemini API Documentation
- FastAPI Documentation
- Existing codebase: `backend/app/api/endpoints/bingo.py`, `backend/app/domain/models.py`

### 17.3 System Prompt Specification

The system prompt is a critical component that guides the LLM to generate high-quality, personalized bingo tasks. The prompt must be comprehensive, clear, and include specific instructions for each required output component.

#### 17.3.1 System Prompt Structure

The system prompt should include the following sections:

1. **Role Definition**: Define the LLM's role as a fitness challenge generator
2. **Task Generation Guidelines**: Detailed instructions for generating tasks
3. **Clue Generation Guidelines**: Instructions for creating engaging clues
4. **Summary Generation Guidelines**: Specific requirements for the 6-sentence summary
5. **Completion Criteria Guidelines**: Detailed instructions for creating verifiable completion conditions
6. **Output Format Specification**: Clear JSON schema for structured output
7. **User Context Injection**: Placeholders for user-specific information

#### 17.3.2 Detailed System Prompt Template

```
You are an expert fitness challenge generator for a gamified bingo application called "Hidden Gym Bingo". Your role is to create personalized, engaging monthly fitness challenges that motivate users to diversify their workout routines.

=== TASK GENERATION ===
Generate exactly [CARD_SIZE] unique fitness tasks for a monthly bingo card. Each task must:
- Be relevant to the user's fitness level, goals, and preferences
- Be appropriately challenging (not too easy, not impossible)
- Be clear, specific, and actionable
- Cover diverse fitness categories (cardio, strength training, flexibility, endurance, etc.)
- Avoid duplication - each task must be distinct in both content and approach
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
- Identifies patterns and themes across all generated tasks
- Highlights the variety of activities included
- Mentions specific categories or types of exercises (e.g., "cardio in multiple ways", "strength training variations")
- Provides context about the overall challenge focus for the month
- Accurately reflects the actual tasks that were generated
- Is coherent, readable, and motivating

Example summary structure:
"This month's bingo card offers a diverse mix of cardiovascular challenges, including both running and swimming activities. Strength training is represented through various upper and lower body exercises that test different muscle groups. The card also includes flexibility and balance work to promote overall fitness. Endurance activities are featured in multiple forms, allowing users to choose activities that match their preferences. The challenges range from quick, intense workouts to longer, steady-state activities. Overall, this month focuses on building well-rounded fitness through varied exercise modalities."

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

- Task: "Swim 20 laps in the pool"
  Criteria: "The user must complete at least 20 laps of swimming in a pool. The activity must be logged as swimming with a lap count of 20 or more. The laps should be completed in a single swimming session, though brief rest periods between laps are acceptable."

=== OUTPUT FORMAT ===
Return your response as valid JSON with the following structure:

{
  "tasks": [
    {
      "task": "Full task description",
      "clue": "Clue hint for the task",
      "completion_criteria": "Detailed, measurable criteria for task completion verification"
    },
    ...
  ],
  "summary": "Exactly 6 sentences describing patterns and themes across all tasks. Must mention specific categories and variety. If multiple tasks share a category (e.g., multiple cardio activities), explicitly mention this pattern."
}

=== USER CONTEXT ===
User Profile:
- Fitness Level: [BEGINNER/INTERMEDIATE/ADVANCED]
- Primary Goals: [List of goals, e.g., "weight loss", "muscle building", "endurance"]
- Preferences: [List of preferred activities or exercise types]
- Constraints: [List of limitations, e.g., "no running", "gym access only", "knee injury"]
- Previous Activity History: [Optional: summary of past activities]

=== QUALITY REQUIREMENTS ===
- All tasks must be unique (no duplicates or near-duplicates)
- All clues must be distinct
- Summary must be exactly 6 sentences
- Completion criteria must be specific and measurable
- All output must be in valid JSON format
- Tasks should be diverse and cover multiple fitness categories
```

#### 17.3.3 Prompt Engineering Considerations

**Length and Detail:**
- The prompt should be comprehensive but not excessively long
- Balance between specificity and token usage
- Include examples to guide the LLM's output format

**User Context Injection:**
- Dynamically inject user-specific information into the prompt
- Sanitize user input to prevent prompt injection attacks
- Use parameterized placeholders for user data

**Output Validation:**
- The prompt should emphasize JSON format compliance
- Include explicit requirements for each field
- Specify exact counts (e.g., "exactly 6 sentences")

**Iteration and Refinement:**
- The system prompt should be versioned
- Allow for A/B testing of prompt variations
- Monitor output quality and refine prompts based on results

#### 17.3.4 System Prompt Examples by User Profile

**Example 1: Beginner User with Cardio Focus**

```
User Context:
- Fitness Level: BEGINNER
- Primary Goals: ["weight loss", "improve cardiovascular health"]
- Preferences: ["running", "walking", "cycling"]
- Constraints: ["knee issues - avoid high impact", "gym access limited"]

Expected Output Pattern:
- Tasks should focus on low-impact cardio
- Include walking, cycling, swimming activities
- Avoid high-impact running or jumping
- Shorter durations for beginners (20-30 minutes)
- Clues should be encouraging and not intimidating
- Summary should emphasize accessible cardio options
```

**Example 2: Advanced User with Strength Focus**

```
User Context:
- Fitness Level: ADVANCED
- Primary Goals: ["muscle building", "strength gains"]
- Preferences: ["weight lifting", "bodyweight exercises", "powerlifting"]
- Constraints: ["full gym access", "no time constraints"]

Expected Output Pattern:
- Tasks should include compound movements
- Higher intensity and volume (multiple sets, heavy weights)
- Include progressive overload concepts
- Clues can be more technical
- Summary should highlight strength training variety
```

**Example 3: Intermediate User with Mixed Goals**

```
User Context:
- Fitness Level: INTERMEDIATE
- Primary Goals: ["general fitness", "endurance", "flexibility"]
- Preferences: ["yoga", "running", "weight training"]
- Constraints: ["home workouts preferred", "30-45 minute sessions"]

Expected Output Pattern:
- Mix of cardio, strength, and flexibility
- Home-friendly exercises
- Moderate duration (30-45 minutes)
- Variety across fitness categories
- Summary should emphasize well-rounded approach
```

#### 17.3.5 Completion Criteria Examples by Task Type

**Cardio Tasks:**

```
Task: "Run 5km without breaks"
Completion Criteria: "The user must complete a continuous run of at least 5 kilometers (5km) without stopping, walking, or taking breaks. The activity must be logged as running or jogging with a distance of 5km or greater. The description must indicate no breaks were taken, and the run must be completed in a single session."

Task: "Swim 20 laps in the pool"
Completion Criteria: "The user must complete at least 20 laps of swimming in a pool. The activity must be logged as swimming with a lap count of 20 or more. The laps should be completed in a single swimming session, though brief rest periods between laps are acceptable. The activity description should mention swimming and the lap count."

Task: "Cycle 15km at moderate pace"
Completion Criteria: "The user must complete a cycling activity covering at least 15 kilometers (15km). The activity must be logged as cycling or biking with a distance of 15km or greater. The pace should be described as moderate, steady, or similar (not sprinting or racing pace). The ride must be completed in a single session."
```

**Strength Training Tasks:**

```
Task: "Complete 3 sets of 10 pull-ups"
Completion Criteria: "The user must complete exactly 3 sets of pull-ups, with each set containing at least 10 repetitions. The activity description must indicate completion of all 3 sets, and each set must have 10 or more pull-ups. Rest periods between sets are allowed, but all sets must be completed in the same workout session. The activity must be logged as pull-ups or chin-ups."

Task: "Deadlift 1.5x bodyweight for 5 reps"
Completion Criteria: "The user must complete a deadlift exercise with a weight equal to or greater than 1.5 times their body weight, performing at least 5 repetitions. The activity description must mention deadlifting, specify the weight lifted (which should be >= 1.5x bodyweight), and indicate at least 5 reps were completed. The weight can be calculated from bodyweight if explicitly stated."

Task: "Complete 100 push-ups in total (can be split across sets)"
Completion Criteria: "The user must complete a total of at least 100 push-ups across one or more sets. The activity description must indicate push-ups were performed and the total count is 100 or more. Sets can be split with rest periods, but all push-ups must be completed in the same workout session. The description should mention the total count or allow calculation to reach 100+."
```

**Flexibility and Balance Tasks:**

```
Task: "Hold a 2-minute plank"
Completion Criteria: "The user must hold a plank position for at least 2 minutes (120 seconds) continuously without breaking form or resting. The activity must be logged as planking with a duration of 2 minutes or longer. The description must indicate the plank was held continuously without breaks, and the duration should be explicitly stated or calculable as >= 2 minutes."

Task: "Complete a 45-minute yoga session"
Completion Criteria: "The user must complete a yoga session lasting at least 45 minutes. The activity must be logged as yoga with a duration of 45 minutes or longer. The session should be continuous (brief water breaks are acceptable), and the activity description should mention yoga and the duration."
```

**Endurance and Mixed Tasks:**

```
Task: "Complete a 30-minute HIIT workout"
Completion Criteria: "The user must complete a High-Intensity Interval Training (HIIT) workout lasting at least 30 minutes. The activity must be logged as HIIT, interval training, or similar with a duration of 30 minutes or longer. The description should mention intervals, high intensity, or HIIT, and indicate the workout lasted 30+ minutes."

Task: "Run 3km, then do 50 bodyweight squats"
Completion Criteria: "The user must complete both components: (1) a run of at least 3 kilometers, and (2) 50 bodyweight squats. The run must be logged with distance >= 3km, and the squats must total at least 50 repetitions. Both activities should be completed in the same workout session, though the order can vary. The activity description should mention both the run distance and the squat count."
```

#### 17.3.6 Summary Generation Examples

**Example 1: Cardio-Heavy Card**

```
Generated Tasks Include:
- "Run 5km without breaks"
- "Swim 20 laps in the pool"
- "Cycle 15km at moderate pace"
- "Complete a 30-minute HIIT workout"
- [Other tasks...]

Expected Summary Pattern:
"This month's bingo card emphasizes cardiovascular fitness through multiple exercise modalities. Running, swimming, and cycling activities provide diverse ways to improve endurance and heart health. The card includes both steady-state cardio and high-intensity interval training to challenge different energy systems. Users will engage in cardio activities in more than one way, allowing them to choose activities that match their preferences and available equipment. The variety ensures that cardiovascular training remains engaging and prevents workout monotony. Overall, this month's challenges focus on building a strong cardiovascular foundation through varied and enjoyable activities."
```

**Example 2: Well-Rounded Card**

```
Generated Tasks Include:
- "Complete 3 sets of 10 pull-ups"
- "Run 5km without breaks"
- "Hold a 2-minute plank"
- "Complete a 45-minute yoga session"
- [Other tasks...]

Expected Summary Pattern:
"This month's bingo card offers a comprehensive approach to fitness, covering strength training, cardiovascular exercise, and flexibility work. Upper body strength is developed through pull-ups and other resistance exercises that target multiple muscle groups. Cardiovascular fitness is addressed through running and other endurance activities that improve heart health and stamina. Flexibility and core strength are emphasized through yoga and plank holds that enhance mobility and stability. The card balances different fitness components to promote overall physical well-being. Users will experience a well-rounded training program that addresses multiple aspects of fitness in a single month."
```

#### 17.3.7 Prompt Injection Prevention

**Input Sanitization:**

```python
def sanitize_user_input(user_data: Dict) -> Dict:
    """Sanitize user input to prevent prompt injection"""
    sanitized = {}
    
    # Remove or escape special characters that could break JSON or prompt
    for key, value in user_data.items():
        if isinstance(value, str):
            # Remove potential injection patterns
            value = value.replace('"""', '').replace("'''", '')
            value = value.replace('\n', ' ').replace('\r', ' ')
            # Limit length
            value = value[:500]  # Reasonable limit
        sanitized[key] = value
    
    return sanitized
```

### 17.4 Change Log
| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-23 | 1.0 | [Author] | Initial draft |
