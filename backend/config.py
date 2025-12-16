"""Configuration settings for the Cybersecurity Assistant backend."""

import os
from typing import Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "gpt-4-turbo")

    # Vector Database Configuration
    vector_db_type: Literal["chroma", "faiss"] = os.getenv("VECTOR_DB_TYPE", "chroma")  # type: ignore
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", "./data/vector_db")

    # Application Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Security Configuration
    max_file_size: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    allowed_file_types: list[str] = [
        ".txt", ".log", ".json", ".csv", ".pdf", ".md"
    ]

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "./logs/app.log")

    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
