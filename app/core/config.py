import logging
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Bug Bounty Assistant API"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./bugbounty.db")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "mock-key")

    class Config:
        env_file = ".env"

settings = Settings()

# Structured Logging Setup
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("bugbounty")
