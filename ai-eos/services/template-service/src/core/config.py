import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = Field("ai-eos-template-service", env="APP_NAME")
    app_version: str = Field("1.0.0", env="APP_VERSION")
    app_env: str = Field("development", env="APP_ENV")
    app_debug: bool = Field(True, env="APP_DEBUG")
    
    # Server
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8001, env="PORT")
    
    # Database
    # Local development defaults to a file-backed SQLite database so the
    # service (and the test suite) runs without a Postgres server. Production
    # deployments set DATABASE_URL explicitly (see docker-compose.prod.yml).
    database_url: str = Field(
        "sqlite:///./ai_eos.db",
        env="DATABASE_URL"
    )
    
    # Redis
    redis_url: str = Field(
        "redis://localhost:6379",
        env="REDIS_URL"
    )
    
    # JWT
    jwt_secret_key: str = Field(
        "your-secret-key-change-in-production",
        env="JWT_SECRET_KEY"
    )
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    
    # ============================================================
    # إعدادات الذكاء الاصطناعي (AI Settings)
    # ============================================================
    
    # OpenAI
    openai_api_key: str = Field(
        "",
        env="OPENAI_API_KEY"
    )
    openai_model: str = Field(
        "gpt-3.5-turbo",
        env="OPENAI_MODEL"
    )
    
    # إعدادات AI العامة
    ai_enabled: bool = Field(True, env="AI_ENABLED")
    ai_mock_mode: bool = Field(True, env="AI_MOCK_MODE")
    ai_max_tokens: int = Field(4096, env="AI_MAX_TOKENS")
    ai_default_temperature: float = Field(0.7, env="AI_DEFAULT_TEMPERATURE")
    
    # Anthropic (مستقبلاً)
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    anthropic_model: str = Field("claude-3-haiku-20240307", env="ANTHROPIC_MODEL")
    
    # Google Gemini (مستقبلاً)
    google_api_key: Optional[str] = Field(None, env="GOOGLE_API_KEY")
    google_model: str = Field("gemini-pro", env="GOOGLE_MODEL")
    
    # Ollama (محلي)
    ollama_url: str = Field("http://localhost:11434", env="OLLAMA_URL")
    ollama_model: str = Field("llama2", env="OLLAMA_MODEL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


# إعدادات عامة للاستخدام في جميع أنحاء التطبيق
settings = Settings()