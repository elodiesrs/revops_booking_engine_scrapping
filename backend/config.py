"""
Application configuration using Pydantic settings.
Environment variables and default settings.
"""

from pydantic_settings import BaseSettings
from typing import List
import os
from dotenv import load_dotenv

# Charger .env uniquement en développement
if os.getenv("ENVIRONMENT") != "production":
    load_dotenv()


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Environment
    environment: str = "development"
    
    # API Configuration
    app_name: str = "Booking Engine Detector API"
    app_version: str = "1.0.0"
    debug: bool = False
    debug_scraping: bool = False
    
    # CORS Settings - Configuration dynamique
    cors_origins: List[str] = []
    
    # Scraper Settings
    scraper_timeout: int = 30  # seconds
    scraper_max_retries: int = 2
    scraper_user_agent: str = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    
    # Performance Settings
    max_concurrent_scrapes: int = 10
    
    # Paths
    patterns_file: str = "../src/data/booking_engine_patterns.json"
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Configuration CORS en fonction de l'environnement
        cors_origins_env = os.getenv("CORS_ORIGINS", "")
        if cors_origins_env:
            # Split par virgule et nettoyer les espaces
            self.cors_origins = [origin.strip() for origin in cors_origins_env.split(",")]
        else:
            # Valeurs par défaut pour développement
            self.cors_origins = [
                "http://localhost:8080",
                "http://localhost:5173",
                "http://localhost:3000",
                "http://127.0.0.1:8080",
                "http://127.0.0.1:5173",
                "http://127.0.0.1:3000",
            ]
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"


# Global settings instance
settings = Settings()


def get_patterns_path() -> str:
    """
    Get the absolute path to the patterns JSON file.
    Handles both development and production paths.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    patterns_path = os.path.join(current_dir, settings.patterns_file)
    
    # Normalize the path
    patterns_path = os.path.normpath(patterns_path)
    
    if not os.path.exists(patterns_path):
        raise FileNotFoundError(
            f"Patterns file not found at {patterns_path}. "
            f"Please ensure booking_engine_patterns.json exists in src/data/"
        )
    
    return patterns_path

