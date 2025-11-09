"""
Configuration management using Pydantic settings.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/meeting_summarizer"
    
    # S3 Storage
    s3_endpoint_url: Optional[str] = None  # For S3-compatible storage (e.g., LocalStack)
    s3_access_key_id: str = "minioadmin"
    s3_secret_access_key: str = "minioadmin"
    s3_bucket_name: str = "audio-files"
    s3_region: str = "us-east-1"
    use_s3: bool = True  # Set to False to use local file storage for development
    
    # Redis (for Celery)
    redis_url: str = "redis://localhost:6379/0"
    
    # LLM Configuration
    llm_api_key: Optional[str] = None
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4-turbo-preview"
    
    # Whisper Configuration
    whisper_model: str = "base"  # tiny, base, small, medium, large
    
    # Application
    api_title: str = "Smart Meeting Summarizer API"
    api_version: str = "1.0.0"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

