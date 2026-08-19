from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Application configuration via Environment Variables.
    """
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    app_name: str = "Karan-Kavach Enterprise"
    environment: str = Field(default="development", description="dev, staging, or prod")
    log_level: str = Field(default="INFO", description="Logging level")
    
    # Model Thresholds
    threshold_low: float = 0.30
    threshold_medium: float = 0.60
    threshold_high: float = 0.80

settings = Settings()
