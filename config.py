import os
from typing import Optional


class Config:
    """Application configuration"""
    
    # Database configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/marketmind"
    )
    
    # AWS Configuration
    AWS_REGION: str = os.getenv("AWS_REGION", "us-west-1")
    
    # Lambda Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Retry configuration
    MAX_RETRY_COUNT: int = int(os.getenv("MAX_RETRY_COUNT", "3"))
    
    # Timezone configuration
    DEFAULT_TIMEZONE: str = os.getenv("DEFAULT_TIMEZONE", "UTC")

