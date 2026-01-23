"""
Unit tests for bingo generation service LLM calls and response parsing.
"""
import pytest
import json
from unittest.mock import Mock, patch, AsyncMock
from pydantic import ValidationError

from app.services.bingo_generation import (
    BingoGenerationService,
    TaskGenerationRequest,
    LLMGenerationResponse,
    GeneratedTask
)


@pytest.fixture
def mock_settings():
    """Mock settings for testing"""
    settings = Mock()
    settings.GOOGLE_API_KEY = "test-api-key"
    settings.GEMINI_MODEL = "gemini-2.5-flash"
    settings.GEMINI_TEMPERATURE = 0.7
    settings.GEMINI_MAX_OUTPUT_TOKENS = 2048
    settings.GEMINI_TOP_P = 0.95
    settings.GEMINI_TOP_K = 40
    settings.LLM_TIMEOUT_SECONDS = 120
    settings.LLM_MAX_RETRIES = 3
    return settings


@pytest.fixture
def service(mock_settings):
    """Create a BingoGenerationService instance with mocked settings"""
    with patch('app.services.bingo_generation.get_settings', return_value=mock_settings):
        with patch('app.services.bingo_generation.genai.Client') as mock_client_class:
            mock_client = Mock()
            mock_client_class.return_value = mock_client
            service = BingoGenerationService()
            service.client = mock_client
            return service


@pytest.fixture
def valid_llm_response_json():
    """Valid LLM response JSON"""
    return {
        "tasks": [
            {
                "task": "Run 5km without breaks",
                "clue": "Endurance cardio challenge",
                "completion_criteria": "The user must complete a continuous run of at least 5 kilometers (5km) without stopping, walking, or taking breaks."
            },
            {
                "task": "Complete 3 sets of 10 pull-ups",
                "clue": "Upper body strength test",
                "completion_criteria": "The user must complete exactly 3 sets of pull-ups, with each set containing at least 10 repetitions."
            }
        ],
        "summary": "This month's bingo card focuses on diverse fitness challenges. The card includes cardio activities like running and cycling. Strength training is represented through bodyweight exercises. Flexibility work is included through yoga sessions. The challenges are designed to be achievable within a month. Overall, the card provides a balanced approach to fitness."
    }


class TestLLMCall:
    """Test cases for _call_llm method"""
    
    def test_call_llm_success_with_parsed_attribute(self, service, valid_llm_response_json):
        """Test successful LLM call when response has .parsed attribute (structured output)"""
        # Setup mock response with parsed data
        mock_response = Mock()
        mock_response.parsed = valid_llm_response_json
        mock_response.text = None
        
        # Setup mock client
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Call method
        prompt = "Generate fitness tasks"
        result = service._call_llm(prompt)
        
        # Verify - parsed should be converted to JSON string
        parsed_result = json.loads(result)
        assert parsed_result == valid_llm_response_json
        mock_models.generate_content.assert_called_once()
        call_kwargs = mock_models.generate_content.call_args
        assert call_kwargs.kwargs['model'] == service.model_name
        assert call_kwargs.kwargs['contents'] == prompt
        assert call_kwargs.kwargs['config'].response_mime_type == "application/json"
    
    def test_call_llm_success_with_text_attribute(self, service, valid_llm_response_json):
        """Test successful LLM call when response has .text attribute"""
        # Setup mock response
        mock_response = Mock()
        mock_response.parsed = None  # No parsed data
        mock_response.text = json.dumps(valid_llm_response_json)
        
        # Setup mock client
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Call method
        prompt = "Generate fitness tasks"
        result = service._call_llm(prompt)
        
        # Verify
        assert result == json.dumps(valid_llm_response_json)
        mock_models.generate_content.assert_called_once()
    
    def test_call_llm_success_with_candidates(self, service, valid_llm_response_json):
        """Test LLM call when response uses candidates structure"""
        # Setup mock response with candidates
        mock_part = Mock()
        mock_part.text = json.dumps(valid_llm_response_json)
        
        mock_content = Mock()
        mock_content.parts = [mock_part]
        
        mock_candidate = Mock()
        mock_candidate.content = mock_content
        
        mock_response = Mock()
        mock_response.text = None  # No direct text attribute
        mock_response.candidates = [mock_candidate]
        
        # Setup mock client
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Call method
        prompt = "Generate fitness tasks"
        result = service._call_llm(prompt)
        
        # Verify
        assert result == json.dumps(valid_llm_response_json)
    
    def test_call_llm_api_error(self, service):
        """Test LLM call when API raises an exception"""
        # Setup mock to raise exception
        mock_models = Mock()
        mock_models.generate_content.side_effect = Exception("API Error")
        service.client.models = mock_models
        
        # Call method and verify exception
        with pytest.raises(ValueError, match="Failed to call LLM"):
            service._call_llm("test prompt")
    
    def test_call_llm_fallback_to_str(self, service):
        """Test LLM call fallback when response doesn't have expected structure"""
        # Setup mock response without text or candidates
        mock_response = Mock()
        mock_response.text = None
        mock_response.candidates = []
        mock_response.__str__ = Mock(return_value="fallback response")
        
        # Setup mock client
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Call method
        result = service._call_llm("test prompt")
        
        # Verify fallback
        assert result == "fallback response"


class TestParseLLMResponse:
    """Test cases for _parse_llm_response method"""
    
    def test_parse_valid_json_response(self, service, valid_llm_response_json):
        """Test parsing a valid JSON response"""
        response_text = json.dumps(valid_llm_response_json)
        result = service._parse_llm_response(response_text)
        
        assert isinstance(result, LLMGenerationResponse)
        assert len(result.tasks) == 2
        assert result.tasks[0].task == "Run 5km without breaks"
        assert result.tasks[0].clue == "Endurance cardio challenge"
        assert result.summary == valid_llm_response_json["summary"]
    
    def test_parse_json_with_markdown_code_block(self, service, valid_llm_response_json):
        """Test parsing JSON wrapped in markdown code blocks"""
        response_text = f"```json\n{json.dumps(valid_llm_response_json)}\n```"
        result = service._parse_llm_response(response_text)
        
        assert isinstance(result, LLMGenerationResponse)
        assert len(result.tasks) == 2
    
    def test_parse_json_with_json_prefix(self, service, valid_llm_response_json):
        """Test parsing JSON with ```json prefix"""
        response_text = f"```json{json.dumps(valid_llm_response_json)}```"
        result = service._parse_llm_response(response_text)
        
        assert isinstance(result, LLMGenerationResponse)
        assert len(result.tasks) == 2
    
    def test_parse_invalid_json_raises_error(self, service):
        """Test that invalid JSON raises ValidationError"""
        invalid_json = "{ invalid json }"
        
        with pytest.raises(ValidationError, match="Invalid JSON response from LLM"):
            service._parse_llm_response(invalid_json)
    
    def test_parse_json_with_trailing_comma_repaired(self, service, valid_llm_response_json):
        """Test that JSON with trailing comma is repaired"""
        # Create JSON with trailing comma (invalid)
        json_with_comma = json.dumps(valid_llm_response_json).rstrip('}') + ',}'
        
        # Should still parse after repair
        result = service._parse_llm_response(json_with_comma)
        assert isinstance(result, LLMGenerationResponse)
    
    def test_parse_json_missing_required_fields(self, service):
        """Test that missing required fields raise ValidationError"""
        incomplete_json = {
            "tasks": [
                {
                    "task": "Run 5km",
                    # Missing clue and completion_criteria
                }
            ],
            # Missing summary
        }
        
        with pytest.raises(ValidationError, match="LLM response validation failed"):
            service._parse_llm_response(json.dumps(incomplete_json))
    
    def test_parse_empty_response_raises_error(self, service):
        """Test that empty response raises error"""
        with pytest.raises(ValidationError):
            service._parse_llm_response("")
    
    def test_parse_response_with_extra_whitespace(self, service, valid_llm_response_json):
        """Test parsing JSON with extra whitespace"""
        response_text = f"\n\n  {json.dumps(valid_llm_response_json)}  \n\n"
        result = service._parse_llm_response(response_text)
        
        assert isinstance(result, LLMGenerationResponse)
        assert len(result.tasks) == 2


class TestLLMCallWithRetry:
    """Test cases for _call_llm_with_retry method"""
    
    @pytest.mark.asyncio
    async def test_call_llm_with_retry_success(self, service, valid_llm_response_json):
        """Test successful retry call"""
        # Setup mock response
        mock_response = Mock()
        mock_response.text = json.dumps(valid_llm_response_json)
        
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Call method
        prompt = "Generate fitness tasks"
        result = await service._call_llm_with_retry(prompt)
        
        # Verify
        assert result == json.dumps(valid_llm_response_json)
    
    @pytest.mark.asyncio
    async def test_call_llm_with_retry_timeout_exhausted(self, service):
        """Test that timeout after all retries raises TimeoutError"""
        import asyncio
        
        mock_models = Mock()
        service.client.models = mock_models
        
        # Mock asyncio.wait_for to always raise TimeoutError
        with patch('app.services.bingo_generation.asyncio.wait_for', side_effect=asyncio.TimeoutError("Timeout")):
            with patch('app.services.bingo_generation.asyncio.sleep'):  # Skip actual sleep in tests
                with pytest.raises(TimeoutError, match="LLM generation timed out after retries"):
                    await service._call_llm_with_retry("test", max_retries=2)
    
    @pytest.mark.asyncio
    async def test_call_llm_with_retry_exception_exhausted(self, service):
        """Test that exception after all retries is re-raised"""
        # Setup mock to always raise exception
        mock_models = Mock()
        mock_models.generate_content.side_effect = Exception("API Error")
        service.client.models = mock_models
        
        with patch('app.services.bingo_generation.asyncio.sleep'):  # Skip actual sleep in tests
            with pytest.raises(Exception, match="API Error"):
                await service._call_llm_with_retry("test", max_retries=2)


class TestFullGenerationFlow:
    """Test the full generation flow with mocked LLM"""
    
    @pytest.mark.asyncio
    async def test_generate_bingo_card_full_flow(self, service, valid_llm_response_json):
        """Test the complete bingo card generation flow"""
        # Expand valid response to have 25 tasks (5x5 card)
        expanded_tasks = []
        for i in range(25):
            expanded_tasks.append({
                "task": f"Task {i+1}",
                "clue": f"Clue {i+1}",
                "completion_criteria": f"Complete task {i+1} with at least 10 repetitions."
            })
        
        full_response = {
            "tasks": expanded_tasks,
            "summary": "This month's bingo card focuses on diverse fitness challenges. The card includes cardio activities like running and cycling. Strength training is represented through bodyweight exercises. Flexibility work is included through yoga sessions. The challenges are designed to be achievable within a month. Overall, the card provides a balanced approach to fitness."
        }
        
        # Setup mock response
        mock_response = Mock()
        mock_response.text = json.dumps(full_response)
        
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Create request
        request = TaskGenerationRequest(
            user_id="test_user",
            month="2025-01",
            card_size=5,
            user_profile={
                "fitness_level": "INTERMEDIATE",
                "goals": ["cardio", "strength"]
            }
        )
        
        # Generate card
        card = await service.generate_bingo_card(request)
        
        # Verify
        assert card.user_id == "test_user"
        assert card.month == "2025-01"
        assert len(card.squares) == 25
        assert card.summary == full_response["summary"]
        assert card.generation_metadata is not None
        assert "generation_time_seconds" in card.generation_metadata
    
    @pytest.mark.asyncio
    async def test_generate_bingo_card_validation_failure(self, service):
        """Test generation when LLM response fails validation"""
        # Create response with wrong number of tasks
        invalid_response = {
            "tasks": [
                {
                    "task": "Task 1",
                    "clue": "Clue 1",
                    "completion_criteria": "Complete task 1."
                }
            ],  # Only 1 task, should be 25 for 5x5 card
            "summary": "Test summary."
        }
        
        # Setup mock response
        mock_response = Mock()
        mock_response.text = json.dumps(invalid_response)
        
        mock_models = Mock()
        mock_models.generate_content.return_value = mock_response
        service.client.models = mock_models
        
        # Create request
        request = TaskGenerationRequest(
            user_id="test_user",
            month="2025-01",
            card_size=5
        )
        
        # Should raise ValidationError
        with pytest.raises(ValidationError, match="Expected 25 tasks"):
            await service.generate_bingo_card(request)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
