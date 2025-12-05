"""
Core configuration settings for Drishtikosh backend.
Loads environment variables and provides centralized access to configuration.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # MongoDB Configuration
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "drishtikosh"
    
    # Google Cloud Configuration
    gcp_project_id: str
    gcp_location: str = "us-central1"
    google_application_credentials: str
    
    # JWT Configuration
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 1440  # 24 hours
    
    # Application Configuration
    app_name: str = "Drishtikosh"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # Audio settings
    audio_output_dir: str = "./audio_outputs"
    
    # Image generation settings
    imagen_model: str = "imagegeneration@005"
    generated_images_dir: str = "./generated_images"
    image_max_size: int = 1024  # pixels
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
