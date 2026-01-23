from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from dotenv import load_dotenv

class Settings(BaseSettings):
    GOOGLE_API_KEY: str = ""
    MONGODB_URL: str = "mongodb://admin:password@localhost:27017/?authSource=admin"
    MONGODB_DATABASE_NAME: str = "hidden_gym_bingo"
    
    # LLM Generation Settings
    GEMINI_MODEL: str = "gemini-2.5-flash"  # or "gemini-1.5-pro", "gemini-1.5-flash"
    GEMINI_TEMPERATURE: float = 0.3
    GEMINI_MAX_OUTPUT_TOKENS: int = 2048
    GEMINI_TOP_P: float = 0.95
    GEMINI_TOP_K: int = 40
    LLM_TIMEOUT_SECONDS: int = 120
    LLM_MAX_RETRIES: int = 3
    BINGO_CARD_SIZE: int = 2  # Default to 2x2 grid (4 tasks)
    
    @field_validator('BINGO_CARD_SIZE')
    @classmethod
    def validate_bingo_card_size(cls, v: int) -> int:
        if not (2 <= v <= 6):
            raise ValueError(f'BINGO_CARD_SIZE must be between 2 and 6 (inclusive), got {v}')
        return v
    
    # Task Verification Settings
    TASK_VERIFICATION_SERVICE: str = "mocked"  # "mocked" or "ai"

    model_config = SettingsConfigDict(env_file=".env", extra='ignore')

def get_settings():
    load_dotenv()
    return Settings()
