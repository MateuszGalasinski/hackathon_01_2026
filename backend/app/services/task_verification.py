from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Tuple
import random
import json
import asyncio
import logging

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.domain.models import BingoCard, BingoSquare, TaskVerificationResult, QARequest, QAResponse, QAMessage
from app.core.config import get_settings

logger = logging.getLogger(__name__)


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
                feedback = f"{precise_clue}"
            else:
                feedback = "Your activity doesn't match this task's requirements."
                precise_clue = None
            
            results.append(TaskVerificationResult(
                square_id=square.square_id,
                task=square.task or "",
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


class VerificationResponse(BaseModel):
    """Model for AI verification response"""
    is_completed: bool
    clue: Optional[str] = None


class AITaskVerificationService(TaskVerificationService):
    """AI-powered implementation using Gemini LLM"""
    
    def __init__(self):
        settings = get_settings()
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required for AI verification service")
        
        self.client = genai.Client(api_key=settings.GOOGLE_API_KEY)
        self.model_name = settings.GEMINI_MODEL or "gemini-2.5-flash"
        self.settings = settings
        self.max_retries = settings.LLM_MAX_RETRIES or 3
        self.timeout = settings.LLM_TIMEOUT_SECONDS or 120
    
    async def verify_activity(
        self, 
        activity_description: str, 
        bingo_card: BingoCard
    ) -> List[TaskVerificationResult]:
        """Verify activity against all tasks using AI"""
        results = []
        
        for square in bingo_card.squares:
            if not square.task:
                continue
            
            # Verify this task
            result = await self._verify_single_task(
                activity_description,
                square
            )
            results.append(result)
        
        return results
    
    async def _verify_single_task(
        self,
        activity_description: str,
        square: BingoSquare
    ) -> TaskVerificationResult:
        """Verify a single task against activity"""
        # Build prompt
        prompt = self._build_verification_prompt(
            activity_description,
            square
        )
        
        # Call LLM with retry logic
        try:
            response = await self._call_llm_with_retry(prompt)
            
            # Parse response
            parsed = self._parse_response(response)
            
            # Build result
            return self._build_result(square, parsed)
        except Exception as e:
            logger.error(f"Error verifying task {square.square_id}: {str(e)}", exc_info=True)
            # Return safe default (not completed) on error
            return TaskVerificationResult(
                square_id=square.square_id,
                task=square.task or "",
                is_completed=False,
                feedback="Verification service temporarily unavailable. Please try again later.",
                precise_clue=None,
                confidence_score=None
            )
    
    def _build_verification_prompt(
        self,
        activity_description: str,
        square: BingoSquare
    ) -> str:
        """Build prompt for task verification"""
        # Use completion_criteria if available, otherwise use task
        criteria = square.completion_criteria or square.task
        
        return f"""You are a fitness activity verification system. Your task is to determine if a user's activity description fulfills a specific fitness task requirement.

TASK TO VERIFY:
{square.task}

COMPLETION CRITERIA:
{criteria}

USER'S ACTIVITY DESCRIPTION:
{activity_description}

INSTRUCTIONS:
1. Analyze the user's activity description carefully
2. Check if it meets ALL requirements specified in the completion criteria
3. IMPORTANT: If the task requires a specific number of series, kilometers, reps, or weight, and the user's activity EXCEEDS those requirements (e.g., task requires 3 sets but user did 4 sets, task requires 5km but user ran 6km, task requires 10 reps but user did 15 reps, task requires 50kg but user lifted 60kg), the activity SHOULD BE CONSIDERED AS FULFILLING THE TASK. Exceeding the minimum requirements is acceptable and counts as completion.
4. Respond with:
   - "is_completed": true if the activity meets or exceeds the task requirements
   - "is_completed": false if the activity does not meet the requirements

5. If the answer is false but the activity is close to meeting the requirements, provide a helpful clue explaining:
   - What specific requirement is missing or not met
   - How close the activity was (e.g., "You ran 4.5km, but need 5km")
   - What the user needs to do to complete the task

6. If the answer is false and the activity is not strongly related to the task, you must omit the clue and provide "unrelated" as the clue.

Be specific and helpful in your clue only if it is related to the task. Reference actual details from the user's activity (e.g., distances, durations, counts) when providing feedback."""
    
    async def _call_llm_with_retry(self, prompt: str) -> str:
        """Call Gemini API with retry logic and structured output"""
        for attempt in range(self.max_retries):
            try:
                # Use asyncio to make the sync call with timeout
                loop = asyncio.get_event_loop()
                response = await asyncio.wait_for(
                    loop.run_in_executor(None, self._call_llm, prompt),
                    timeout=self.timeout
                )
                return response
            except asyncio.TimeoutError:
                logger.warning(f"LLM timeout on attempt {attempt + 1}/{self.max_retries}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)
                else:
                    raise TimeoutError("LLM verification timed out after retries")
            except Exception as e:
                logger.error(f"LLM error on attempt {attempt + 1}/{self.max_retries}: {str(e)}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    await asyncio.sleep(wait_time)
                else:
                    raise
    
    def _call_llm(self, prompt: str) -> str:
        """Make synchronous call to LLM with structured output"""
        try:
            # Get JSON schema for structured output
            response_schema = VerificationResponse.model_json_schema()
            
            # Use structured output to enforce JSON schema compliance
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,  # Lower temperature for more consistent verification
                    top_p=self.settings.GEMINI_TOP_P,
                    top_k=self.settings.GEMINI_TOP_K,
                    response_mime_type="application/json",  # Force JSON output
                    response_schema=response_schema,  # Enforce schema compliance
                )
            )
            
            # Extract text from response
            if hasattr(response, 'parsed') and response.parsed is not None:
                # If parsed data is available, convert back to JSON string
                return json.dumps(response.parsed, default=str)
            elif hasattr(response, 'text') and response.text:
                return response.text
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
    
    def _parse_response(self, response: str) -> Dict:
        """Parse LLM response"""
        try:
            json_str = response.strip()
            
            # Remove any markdown code blocks if present
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.startswith("```"):
                json_str = json_str[3:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            json_str = json_str.strip()
            
            # Parse JSON
            parsed = json.loads(json_str)
            
            # Validate structure
            if not isinstance(parsed, dict):
                raise ValueError("Response is not a JSON object")
            
            # Ensure is_completed is boolean
            if "is_completed" not in parsed:
                raise ValueError("Response missing 'is_completed' field")
            
            parsed["is_completed"] = bool(parsed["is_completed"])
            
            # Validate clue is string or null
            if "clue" in parsed and parsed["clue"] is not None:
                parsed["clue"] = str(parsed["clue"])
            else:
                parsed["clue"] = None
            
            return parsed
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            raise ValueError(f"Invalid JSON response: {str(e)}")
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            raise ValueError(f"Failed to parse response: {str(e)}")
    
    def _build_result(
        self,
        square: BingoSquare,
        parsed: Dict
    ) -> TaskVerificationResult:
        """Build TaskVerificationResult from parsed response"""
        is_completed = parsed.get("is_completed", False)
        clue = parsed.get("clue")
        
        if is_completed:
            feedback = f"Great job! You completed the task: {square.task}."
        elif clue:
            feedback = f"{clue}"
        else:
            feedback = "Your activity doesn't match this task's requirements."
        
        return TaskVerificationResult(
            square_id=square.square_id,
            task=square.task or "",
            is_completed=is_completed,
            feedback=feedback,
            precise_clue=clue,
            confidence_score=None  # Could be added in future
        )
    
    async def verify_activity_with_qa(
        self,
        activity_description: str,
        bingo_card: BingoCard,
        qa_responses: Optional[List[QAResponse]] = None
    ) -> Tuple[List[TaskVerificationResult], List[QARequest]]:
        """Verify activity and return Q&A requests if needed
        
        Args:
            activity_description: User's activity description
            bingo_card: Bingo card to verify against
            qa_responses: List of Q&A responses (questions and answers) in chronological order
        
        Returns:
            Tuple of (verification_results, qa_requests)
            - verification_results: Complete verification results for all tasks
            - qa_requests: List of QARequest objects (empty if no more questions needed)
        """
        results = []
        qa_requests = []
        
        if qa_responses:
            # We have Q&A responses, process verification with Q&A context
            # Group Q&A responses by task
            qa_by_task: Dict[int, List[QAResponse]] = {}
            for qa in qa_responses:
                if qa.square_id not in qa_by_task:
                    qa_by_task[qa.square_id] = []
                qa_by_task[qa.square_id].append(qa)
            
            # Verify each task with its Q&A context
            for square in bingo_card.squares:
                if not square.task:
                    continue
                
                task_qa = qa_by_task.get(square.square_id, [])
                if task_qa:
                    # Process with Q&A context and determine if more questions needed
                    result, next_question = await self._verify_with_qa_and_get_next_question(
                        activity_description,
                        square,
                        task_qa
                    )
                    if next_question:
                        qa_requests.append(next_question)
                    results.append(result)
                else:
                    # No Q&A for this task yet, do initial verification
                    result, qa_request = await self._verify_and_check_qa_needed(
                        activity_description,
                        square
                    )
                    if qa_request:
                        qa_requests.append(qa_request)
                    results.append(result)
        else:
            # Initial verification - gather all initial questions for all tasks
            for square in bingo_card.squares:
                if not square.task:
                    continue
                
                result, qa_request = await self._verify_and_check_qa_needed(
                    activity_description,
                    square
                )
                if qa_request:
                    qa_requests.append(qa_request)
                
                results.append(result)
        
        return results, qa_requests
    
    async def _verify_and_check_qa_needed(
        self,
        activity_description: str,
        square: BingoSquare
    ) -> Tuple[TaskVerificationResult, Optional[QARequest]]:
        """Verify task and determine if Q&A is needed
        
        Returns:
            Tuple of (verification_result, qa_request)
            - verification_result: Current verification result
            - qa_request: Initial question if Q&A needed, None if sufficient info
        """
        # First, do initial verification
        result = await self._verify_single_task(activity_description, square)
        
        # Check if we need Q&A (if not completed and activity is ambiguous)
        if not result.is_completed:
            # Check if Q&A would help
            needs_qa = await self._check_if_qa_needed(activity_description, square, result)
            if needs_qa:
                # Generate initial question
                question = await self._generate_initial_question(activity_description, square, result)
                if question and square.task:
                    qa_request = QARequest(
                        square_id=square.square_id,
                        task=square.task,
                        question=question,
                        question_number=1,
                        max_questions=5
                    )
                    return result, qa_request
        
        return result, None
    
    async def _verify_with_qa_and_get_next_question(
        self,
        activity_description: str,
        square: BingoSquare,
        qa_responses: List[QAResponse]
    ) -> Tuple[TaskVerificationResult, Optional[QARequest]]:
        """Verify task with Q&A context and determine if more questions needed
        
        Returns:
            Tuple of (verification_result, next_qa_request)
            - verification_result: Current verification result (may be updated after Q&A)
            - next_qa_request: Next question if more info needed, None if sufficient
        """
        # Build conversation history from Q&A responses
        conversation = []
        for qa in qa_responses:
            conversation.append(QAMessage(role="ai", content=qa.question, timestamp=qa.timestamp))
            conversation.append(QAMessage(role="user", content=qa.answer, timestamp=qa.timestamp))
        
        # Verify with Q&A context
        result = await self._verify_with_qa_context(activity_description, square, qa_responses)
        
        # Check if we have enough information or need more
        if not result.is_completed and len(qa_responses) < 5:  # Max 5 questions per task
            needs_more = await self._check_if_more_qa_needed(
                activity_description,
                square,
                conversation,
                result
            )
            if needs_more:
                # Generate next question
                next_question = await self._generate_next_question(
                    activity_description,
                    square,
                    conversation,
                    result
                )
                if next_question and square.task:
                    next_qa_request = QARequest(
                        square_id=square.square_id,
                        task=square.task,
                        question=next_question,
                        question_number=len(qa_responses) + 1,
                        max_questions=5
                    )
                    return result, next_qa_request
        
        return result, None
    
    async def _verify_with_qa_context(
        self,
        activity_description: str,
        square: BingoSquare,
        qa_responses: List[QAResponse]
    ) -> TaskVerificationResult:
        """Verify task with Q&A context included"""
        if not square.task:
            return TaskVerificationResult(
                square_id=square.square_id,
                task="",
                is_completed=False,
                feedback="Task not available.",
                precise_clue=None,
                confidence_score=None
            )
        
        # Build conversation summary
        qa_summary = "\n\nQ&A Context:\n"
        for qa in qa_responses:
            qa_summary += f"Q: {qa.question}\nA: {qa.answer}\n"
        
        # Build enhanced prompt with Q&A context
        criteria = square.completion_criteria or square.task or ""
        prompt = f"""You are a fitness activity verification system. Your task is to determine if a user's activity description fulfills a specific fitness task requirement.

TASK TO VERIFY:
{square.task}

COMPLETION CRITERIA:
{criteria}

USER'S ACTIVITY DESCRIPTION:
{activity_description}
{qa_summary}

INSTRUCTIONS:
1. Analyze the user's activity description and Q&A responses carefully
2. Check if it meets ALL requirements specified in the completion criteria
3. IMPORTANT: If the task requires a specific number of series, kilometers, reps, or weight, and the user's activity EXCEEDS those requirements (e.g., task requires 3 sets but user did 4 sets, task requires 5km but user ran 6km, task requires 10 reps but user did 15 reps, task requires 50kg but user lifted 60kg), the activity SHOULD BE CONSIDERED AS FULFILLING THE TASK. Exceeding the minimum requirements is acceptable and counts as completion.
4. Respond with:
   - "is_completed": true if the activity meets or exceeds the task requirements (considering Q&A context)
   - "is_completed": false if the activity does not meet the requirements

5. If the answer is false but the activity is close to meeting the requirements, provide a helpful clue explaining:
   - What specific requirement is missing or not met
   - How close the activity was (e.g., "You ran 4.5km, but need 5km")
   - What the user needs to do to complete the task

6. If the answer is false and the activity is not strongly related to the task, you must omit the clue and provide "unrelated" as the clue.

Be specific and helpful in your clue only if it is related to the task. Reference actual details from the user's activity and Q&A responses when providing feedback."""
        
        try:
            response = await self._call_llm_with_retry(prompt)
            parsed = self._parse_response(response)
            return self._build_result(square, parsed)
        except Exception as e:
            logger.error(f"Error verifying task {square.square_id} with Q&A: {str(e)}", exc_info=True)
            return TaskVerificationResult(
                square_id=square.square_id,
                task=square.task or "",
                is_completed=False,
                feedback="Verification service temporarily unavailable. Please try again later.",
                precise_clue=None,
                confidence_score=None
            )
    
    async def _check_if_qa_needed(
        self,
        activity_description: str,
        square: BingoSquare,
        result: TaskVerificationResult
    ) -> bool:
        """Check if Q&A would help clarify ambiguous activity"""
        # If task is completed, no Q&A needed
        if result.is_completed:
            return False
        
        # If there's no precise clue or it's unrelated, no Q&A needed
        if not result.precise_clue or result.precise_clue == "unrelated":
            return False
        
        # Check if activity description is vague
        if not square.task:
            return False
        
        prompt = f"""Determine if the user's activity description is ambiguous and would benefit from clarification questions.

TASK:
{square.task}

ACTIVITY DESCRIPTION:
{activity_description}

VERIFICATION RESULT:
- Completed: {result.is_completed}
- Feedback: {result.feedback}
- Clue: {result.precise_clue}

Respond with JSON:
{{
    "needs_clarification": true/false,
    "reason": "brief explanation"
}}

The activity needs clarification if:
- It's vague or missing specific details (e.g., "ran" without distance, "did pull-ups" without count)
- It's close to meeting requirements but missing key information
- Additional context would help determine if task is completed

The activity does NOT need clarification if:
- It clearly doesn't match the task (unrelated)
- It's already clear what's missing and no questions would help"""
        
        try:
            response = await self._call_llm_with_retry(prompt)
            parsed = self._parse_qa_check_response(response)
            return parsed.get("needs_clarification", False)
        except Exception as e:
            logger.error(f"Error checking if Q&A needed: {str(e)}")
            return False  # Default to no Q&A on error
    
    async def _check_if_more_qa_needed(
        self,
        activity_description: str,
        square: BingoSquare,
        conversation: List[QAMessage],
        result: TaskVerificationResult
    ) -> bool:
        """Check if more Q&A is needed after receiving answers"""
        if result.is_completed:
            return False
        
        # Build conversation summary
        conv_summary = "\n".join([f"{msg.role}: {msg.content}" for msg in conversation])
        
        prompt = f"""Determine if more clarification questions are needed based on the conversation so far.

TASK:
{square.task}

ACTIVITY DESCRIPTION:
{activity_description}

CONVERSATION:
{conv_summary}

CURRENT VERIFICATION RESULT:
- Completed: {result.is_completed}
- Feedback: {result.feedback}

Respond with JSON:
{{
    "needs_more_info": true/false,
    "reason": "brief explanation"
}}

More info is needed if:
- Task is still not completed and key information is still missing
- Answers provided don't fully clarify whether task requirements are met

More info is NOT needed if:
- Task is now clearly completed
- Task is clearly not completed and no more questions would help
- Maximum useful questions have been asked"""
        
        try:
            response = await self._call_llm_with_retry(prompt)
            parsed = self._parse_qa_check_response(response)
            return parsed.get("needs_more_info", False)
        except Exception as e:
            logger.error(f"Error checking if more Q&A needed: {str(e)}")
            return False
    
    async def _generate_initial_question(
        self,
        activity_description: str,
        square: BingoSquare,
        result: TaskVerificationResult
    ) -> Optional[str]:
        """Generate initial clarification question"""
        if not square.task:
            return None
        """Generate initial clarification question"""
        criteria = square.completion_criteria or square.task
        
        prompt = f"""Generate a single, clear clarification question to help determine if the user's activity meets the task requirements.

TASK:
{square.task}

COMPLETION CRITERIA:
{criteria}

ACTIVITY DESCRIPTION:
{activity_description}

CURRENT VERIFICATION:
- Feedback: {result.feedback}
- Clue: {result.precise_clue}

Respond with JSON:
{{
    "question": "single clear question that asks for missing information"
}}

CRITICAL INSTRUCTIONS:
- DO NOT mention the exact conditions or requirements of the task in the question
- DO NOT say things like "the task is to..." or "the task requires..."
- Instead, ask about specific details from the user's activity that would confirm if they fulfilled the task
- The question should be indirect and verification-focused

Examples:
- If task is "run 5km with personal best time" and user submits "ran 5km today", ask "Was it your record time?" (NOT "Did you set a personal best?")
- If task is "do cardio for 45 min" and user submits "ran 5km", ask "How long did the run take?" (NOT "The task is to run for 45min, did you run for 45min?")

The question should:
- Be specific and focused on one piece of missing information
- Be easy to answer (yes/no or short answer)
- Ask about details from the user's activity that confirm task fulfillment
- Not mention task requirements directly
- Not be redundant with information already in activity description"""
        
        try:
            response = await self._call_llm_with_retry(prompt)
            parsed = self._parse_qa_question_response(response)
            return parsed.get("question")
        except Exception as e:
            logger.error(f"Error generating initial question: {str(e)}")
            return None
    
    async def _generate_next_question(
        self,
        activity_description: str,
        square: BingoSquare,
        conversation: List[QAMessage],
        result: TaskVerificationResult
    ) -> Optional[str]:
        """Generate next clarification question based on conversation"""
        if not square.task:
            return None
        
        criteria = square.completion_criteria or square.task or ""
        conv_summary = "\n".join([f"{msg.role}: {msg.content}" for msg in conversation])
        
        prompt = f"""Generate the next clarification question based on the conversation so far.

TASK:
{square.task}

COMPLETION CRITERIA:
{criteria}

ACTIVITY DESCRIPTION:
{activity_description}

CONVERSATION SO FAR:
{conv_summary}

CURRENT VERIFICATION:
- Feedback: {result.feedback}

Respond with JSON:
{{
    "question": "single clear follow-up question"
}}

CRITICAL INSTRUCTIONS:
- DO NOT mention the exact conditions or requirements of the task in the question
- DO NOT say things like "the task is to..." or "the task requires..."
- Instead, ask about specific details from the user's activity that would confirm if they fulfilled the task
- The question should be indirect and verification-focused

Examples:
- If task is "run 5km with personal best time" and user submits "ran 5km today", ask "Was it your record time?" (NOT "Did you set a personal best?")
- If task is "do cardio for 45 min" and user submits "ran 5km", ask "How long did the run take?" (NOT "The task is to run for 45min, did you run for 45min?")

The question should:
- Build on previous answers
- Ask for remaining missing information about the user's activity
- Be specific and focused
- Ask about details that confirm task fulfillment without mentioning task requirements
- Not repeat information already gathered"""
        
        try:
            response = await self._call_llm_with_retry(prompt)
            parsed = self._parse_qa_question_response(response)
            return parsed.get("question")
        except Exception as e:
            logger.error(f"Error generating next question: {str(e)}")
            return None
    
    def _parse_qa_check_response(self, response: str) -> Dict:
        """Parse Q&A check response"""
        try:
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.startswith("```"):
                json_str = json_str[3:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            json_str = json_str.strip()
            
            parsed = json.loads(json_str)
            if not isinstance(parsed, dict):
                raise ValueError("Response is not a JSON object")
            
            return parsed
        except Exception as e:
            logger.error(f"Error parsing Q&A check response: {str(e)}")
            return {"needs_clarification": False, "needs_more_info": False}
    
    def _parse_qa_question_response(self, response: str) -> Dict:
        """Parse Q&A question generation response"""
        try:
            json_str = response.strip()
            if json_str.startswith("```json"):
                json_str = json_str[7:]
            if json_str.startswith("```"):
                json_str = json_str[3:]
            if json_str.endswith("```"):
                json_str = json_str[:-3]
            json_str = json_str.strip()
            
            parsed = json.loads(json_str)
            if not isinstance(parsed, dict):
                raise ValueError("Response is not a JSON object")
            
            return parsed
        except Exception as e:
            logger.error(f"Error parsing Q&A question response: {str(e)}")
            return {"question": None}


def get_task_verification_service() -> TaskVerificationService:
    """Factory function to get configured verification service"""
    settings = get_settings()
    service_type = settings.TASK_VERIFICATION_SERVICE.lower()
    
    if service_type == "ai":
        return AITaskVerificationService()
    else:
        return MockedTaskVerificationService()
