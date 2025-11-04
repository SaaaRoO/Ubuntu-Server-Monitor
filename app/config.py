from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    app_name: str = "Ubuntu Server Monitor API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Cache settings
    cache_ttl: int = 5  # seconds
    metrics_cache_ttl: int = 2  # seconds for metrics
    
    # API settings
    api_v1_prefix: str = "/api/v1"
    
    # CORS settings
    cors_origins: list[str] = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()


