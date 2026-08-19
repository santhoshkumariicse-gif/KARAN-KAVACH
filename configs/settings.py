from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings using Pydantic."""

    environment: Literal["development", "production", "testing"] = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"

    # Sandbox Limits
    sandbox_limits_max_memory: str = "512M"
    sandbox_limits_max_cpu: float = 1.0

    # Timeouts
    request_timeout: int = 30
    execution_timeout: int = 300

    # Feature Flags and Modes
    allowed_target_modes: str = "internal,sandbox"
    feature_flags_enable_ai: bool = False

    # CORS
    cors_origins: str = "*"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    def get_cors_origins(self) -> list[str]:
        if self.is_production and self.cors_origins == "*":
            # Prevent permissive wildcard CORS in production
            return []
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
