from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

class Settings(BaseSettings):
    GOOGLE_API_KEY: str = ""
    MONGODB_URL: str = "mongodb://admin:password@localhost:27017/?authSource=admin"
    MONGODB_DATABASE_NAME: str = "hidden_gym_bingo"

    model_config = SettingsConfigDict(env_file=".env", extra='ignore')

def get_settings():
    load_dotenv()
    return Settings()
