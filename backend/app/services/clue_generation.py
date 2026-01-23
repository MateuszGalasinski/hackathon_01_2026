"""
Clue generation service for buyable clues feature.

This service uses Google Gemini API to generate progressive clues
that help users discover their bingo card tasks.
"""
from typing import List, Optional
from google import genai
from google.genai import types
from app.core.config import get_settings
import logging
import asyncio

logger = logging.getLogger(__name__)


class ClueGenerationService:
    """Service for generating progressive clues using LLM"""
    
    def __init__(self):
        settings = get_settings()
        self.client = genai.Client(api_key=settings.GOOGLE_API_KEY)
        self.model_name = settings.GEMINI_MODEL or "gemini-2.5-flash"
        self.settings = settings
    
    def _build_clue_prompt(
        self,
        task: str,
        existing_clues: List[str],
        clue_number: int
    ) -> str:
        """Build prompt for clue generation based on progression rules"""
        
        # Determine progression level description
        if clue_number == 1:
            progression_desc = "Be very cryptic and not obviously point to the task. Make it mysterious and intriguing."
        elif clue_number == 2:
            progression_desc = "Mention the specific category (e.g., 'strength training', 'cardio', 'social activity', 'flexibility', etc.)."
        elif clue_number == 3:
            progression_desc = "Mention specific metrics (time, distance, weight, number of reps)."
        else:
            progression_desc = "Provide additional helpful hints without fully revealing the task. Be more specific than previous clues."
        
        # Build existing clues list text
        existing_clues_text = ""
        if existing_clues:
            existing_clues_text = "\n\nExisting clues (do not duplicate or repeat these):\n"
            for i, clue in enumerate(existing_clues, 1):
                existing_clues_text += f"{i}. {clue}\n"
        else:
            existing_clues_text = "\n\nNo existing clues yet (this is the first clue)."
        
        prompt = f"""Generate a clue for a fitness task. The clue should:

1. If this is the 1st clue: {progression_desc if clue_number == 1 else "Be very cryptic and not obviously point to the task. Look for references to a movie, song or literature"}
2. If this is the 2nd clue: {progression_desc if clue_number == 2 else "Mention the specific category"}
3. If this is the 3rd clue: {progression_desc if clue_number == 3 else "Mention specific metrics"}
3. If this is the 4th clue: {progression_desc if clue_number == 4 else "Mention specific type of exercise"}
4. If this is the 5th clue: {progression_desc if clue_number >= 5 else "Provide additional helpful hints"}

Task: {task}
{existing_clues_text}

Clue number: {clue_number} (out of 5 maximum)

Generate a single clue text that follows the progression rules above. The clue should be:
- Unique and not duplicate any existing clues
- Progressively more revealing than previous clues
- Engaging and motivating
- A short phrase or sentence (typically 2-10 words)

Return ONLY the clue text, nothing else. No explanations, no JSON, just the clue itself."""
        
        return prompt
    
    async def generate_clue(
        self,
        task: str,
        existing_clues: List[str],
        clue_number: int,
        temperature: Optional[float] = None
    ) -> str:
        """Generate a progressive clue for a task
        
        Args:
            task: The task description (hidden from user)
            existing_clues: List of all existing clues for this task
            clue_number: The clue number (1-5) indicating progression level
            temperature: Temperature for LLM generation (default: 0.8 for creative clues)
            
        Returns:
            Generated clue text
            
        Raises:
            TimeoutError: If generation times out
            Exception: If generation fails after retries
        """
        if clue_number < 1 or clue_number > 5:
            raise ValueError("Clue number must be between 1 and 5")
        
        if len(existing_clues) >= 5:
            raise ValueError("Maximum clues (5) already reached")
        
        # Use higher temperature for clue generation (more creative)
        # Default to 0.8 if not specified
        if temperature is None:
            temperature = 0.8
        
        prompt = self._build_clue_prompt(task, existing_clues, clue_number)
        
        try:
            clue = await self._call_llm_with_retry(prompt, temperature=temperature)
            # Clean up the clue (remove quotes, extra whitespace)
            clue = clue.strip().strip('"').strip("'").strip()
            return clue
        except Exception as e:
            logger.error(f"Clue generation failed: {str(e)}", exc_info=True)
            raise
    
    async def _call_llm_with_retry(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_retries: Optional[int] = None
    ) -> str:
        """Call LLM API with exponential backoff retry logic
        
        Args:
            prompt: The prompt to send to the LLM
            temperature: Temperature for LLM generation (default: from settings)
            max_retries: Maximum number of retry attempts
        """
        if max_retries is None:
            max_retries = self.settings.LLM_MAX_RETRIES
        
        if temperature is None:
            temperature = self.settings.GEMINI_TEMPERATURE
        
        # Ensure max_retries is at least 1
        if max_retries < 1:
            max_retries = 1
        
        for attempt in range(max_retries):
            try:
                # Use asyncio to make the sync call with timeout
                loop = asyncio.get_event_loop()
                response = await asyncio.wait_for(
                    loop.run_in_executor(None, self._call_llm, prompt, temperature),
                    timeout=self.settings.LLM_TIMEOUT_SECONDS
                )
                return response
            except asyncio.TimeoutError:
                logger.warning(f"LLM timeout on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)
                else:
                    raise TimeoutError("Clue generation timed out after retries")
            except Exception as e:
                logger.error(f"LLM error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    await asyncio.sleep(wait_time)
                else:
                    raise
        
        # This should never be reached, but satisfies type checker
        raise RuntimeError("Unexpected end of retry loop")
    
    def _call_llm(self, prompt: str, temperature: Optional[float] = None) -> str:
        """Make synchronous call to LLM for clue generation.
        
        Args:
            prompt: The prompt to send to the LLM
            temperature: Temperature for LLM generation (default: from settings)
        
        Returns:
            Plain text clue (not JSON).
        """
        if temperature is None:
            temperature = self.settings.GEMINI_TEMPERATURE
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    top_p=self.settings.GEMINI_TOP_P,
                    top_k=self.settings.GEMINI_TOP_K,
                )
            )
            
            # Extract text from response
            if not response.text:
                raise ValueError("Empty response from LLM")
            
            return response.text.strip()
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
