from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "ExamPrep Bot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database - HARDCODED FOR STABILITY
    DATABASE_URL: str = "sqlite:///./exam_prep_final.db"
    
    # Security - HARDCODED FOR STABILITY
    SECRET_KEY: str = "examprep-bot-super-secret-key-12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 600  # 10 hours for study sessions
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    EMBEDDING_MODEL: str = "text-embedding-ada-002"
    
    # File Upload
    UPLOAD_DIR: str = "._uploads"
    MAX_UPLOAD_SIZE: int = 500 * 1024 * 1024  # 500MB
    ALLOWED_EXTENSIONS: list = [".pdf"]
    
    # AI Settings
    SUMMARY_MAX_TOKENS: int = 500
    MCQ_COUNT_DEFAULT: int = 10
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

# Final override to ensure stability regardless of .env or env vars
settings.DATABASE_URL = "sqlite:///./exam_prep_final.db"
settings.SECRET_KEY = "examprep-bot-super-secret-key-12345"
