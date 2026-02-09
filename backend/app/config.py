import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/transitsync")
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    
    # Graph algorithm settings
    DEFAULT_BUFFER_TIME: int = 5  # minutes
    CROWD_PENALTY_WEIGHT: float = 0.3
    DELAY_PENALTY_WEIGHT: float = 0.5

settings = Settings()
