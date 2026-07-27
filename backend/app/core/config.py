import os
from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings loaded from environment variables or .env file.
    Follows 12-Factor App methodology for configuration management.
    """
    PROJECT_NAME: str = "AI Virtual Assistant Chatbot"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    
    # Server settings
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    
    # CORS settings - allows comma separated string or list
    ALLOWED_ORIGINS: Union[str, List[str]] = "http://localhost,http://localhost:5173,http://localhost:80"
    
    # Database configuration
    DATABASE_URL: str = "sqlite:///./chatbot.db"
    
    # Google Gemini AI settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    
    # Prometheus telemetry flag
    PROMETHEUS_METRICS_ENABLED: bool = True
    
    # Logging configuration
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Convert ALLOWED_ORIGINS string into a clean list of origins."""
        if isinstance(self.ALLOWED_ORIGINS, list):
            return self.ALLOWED_ORIGINS
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


# Global settings singleton
settings = Settings()
