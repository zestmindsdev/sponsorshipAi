"""
Sponsorship AI - Core Configuration
Senior-level implementation with proper validation and security
"""
from functools import lru_cache
from typing import Optional
from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration with validation"""
    
    # Application
    APP_NAME: str = "Sponsorship AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = Field(default="development", pattern="^(development|staging|production)$")
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: list[str] = ["*"]  # Changed default to allow all
    
    # Database
    DATABASE_URL: PostgresDsn
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_ECHO: bool = False
    
    # Security
    SECRET_KEY: str = Field(min_length=32)
    API_KEY: str = Field(min_length=16)  # For Make.com webhooks
    
    # AI/LLM (Optional - will use mock if not provided)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_MAX_TOKENS: int = 2000
    OPENAI_TEMPERATURE: float = 0.7
    
    # Anthropic Claude (fallback)
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    
    # Enrichment APIs
    APOLLO_API_KEY: Optional[str] = None
    APOLLO_BASE_URL: str = "https://api.apollo.io/v1"
    APOLLO_RATE_LIMIT_PER_DAY: int = 1000
    
    LUSHA_API_KEY: Optional[str] = None
    LUSHA_BASE_URL: str = "https://api.lusha.com/v1"
    
    # Email sending
    KIT_API_KEY: Optional[str] = None
    KIT_BASE_URL: str = "https://api.kit.com/v3"
    KIT_WEBHOOK_SECRET: Optional[str] = None
    
    # Airtable
    AIRTABLE_API_KEY: Optional[str] = None
    AIRTABLE_BASE_ID: Optional[str] = None
    
    # Rate limiting
    RATE_LIMIT_ENRICHMENT_PER_HOUR: int = 100
    RATE_LIMIT_EMAIL_SEND_PER_DAY: int = 400
    
    # Redis (for rate limiting and caching)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | list[str] | None) -> list[str]:
        if v is None or v == "":
            return ["*"]  # Default to allow all if not specified
        if isinstance(v, str):
            if not v.strip():
                return ["*"]
            return [i.strip() for i in v.split(",")]
        return v


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton"""
    return Settings()


settings = get_settings()
