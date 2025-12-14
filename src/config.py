"""Configuration management for Note Summarizer application.

This module provides centralized configuration management using Pydantic Settings.
It loads configuration values from environment variables and .env files, with
proper type validation and default values.

The configuration supports:
- OpenAI API integration settings
- Audio processing parameters
- Application runtime configuration
- Server deployment settings

Example:
    >>> from src.config import get_settings
    >>> settings = get_settings()
    >>> print(settings.OPENAI_MODEL)
    'whisper-1'
    >>> print(settings.supported_formats_list)
    ['mp3', 'wav', 'm4a', 'ogg']
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support.

    This class defines all configuration parameters for the Note Summarizer
    application. It uses Pydantic Settings to load values from environment
    variables or a .env file, with automatic type validation and conversion.

    Attributes:
        OPENAI_API_KEY (str): OpenAI API key for authentication. Required.
        OPENAI_MODEL (str): OpenAI model to use for transcription.
            Defaults to 'whisper-1'.
        MAX_AUDIO_SIZE_MB (int): Maximum allowed audio file size in megabytes.
            Defaults to 25.
        SUPPORTED_FORMATS (str): Comma-separated list of supported audio formats.
            Defaults to 'mp3,wav,m4a,ogg'.
        DEFAULT_LANGUAGE (str): Default language code for transcription.
            Defaults to 'en'.
        LOG_LEVEL (str): Logging level for the application.
            Defaults to 'INFO'.
        API_VERSION (str): API version identifier.
            Defaults to 'v1'.
        ENVIRONMENT (str): Current environment (development, staging, production).
            Defaults to 'development'.
        HOST (str): Host address for the API server.
            Defaults to '0.0.0.0'.
        PORT (int): Port number for the API server.
            Defaults to 8000.

    Example:
        >>> settings = Settings()
        >>> settings.OPENAI_MODEL
        'whisper-1'
        >>> settings.MAX_AUDIO_SIZE_MB
        25
    """

    # OpenAI Configuration
    OPENAI_API_KEY: str = Field(
        ...,
        description="OpenAI API key for authentication (required)"
    )
    OPENAI_MODEL: str = Field(
        default="whisper-1",
        description="OpenAI model to use for transcription"
    )

    # Audio Processing Configuration
    MAX_AUDIO_SIZE_MB: int = Field(
        default=25,
        description="Maximum allowed audio file size in megabytes",
        ge=1,
        le=100
    )
    SUPPORTED_FORMATS: str = Field(
        default="mp3,wav,m4a,ogg",
        description="Comma-separated list of supported audio formats"
    )
    DEFAULT_LANGUAGE: str = Field(
        default="en",
        description="Default language code for transcription"
    )

    # Application Configuration
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    API_VERSION: str = Field(
        default="v1",
        description="API version identifier"
    )
    ENVIRONMENT: str = Field(
        default="development",
        description="Current environment (development, staging, production)"
    )

    # Server Configuration
    HOST: str = Field(
        default="0.0.0.0",
        description="Host address for the API server"
    )
    PORT: int = Field(
        default=8000,
        description="Port number for the API server",
        ge=1,
        le=65535
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def supported_formats_list(self) -> list[str]:
        """Convert the comma-separated formats string to a list.

        This property parses the SUPPORTED_FORMATS string and returns
        a list of individual format strings, with whitespace stripped.

        Returns:
            List[str]: List of supported audio format extensions.

        Example:
            >>> settings = Settings(OPENAI_API_KEY="test")
            >>> settings.SUPPORTED_FORMATS = "mp3, wav, m4a"
            >>> settings.supported_formats_list
            ['mp3', 'wav', 'm4a']
        """
        return [fmt.strip() for fmt in self.SUPPORTED_FORMATS.split(",")]


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings instance.

    This function creates and caches a single Settings instance for the
    application lifecycle. Using lru_cache ensures that the .env file
    is only read once, improving performance.

    Returns:
        Settings: Cached settings instance with all configuration values.

    Raises:
        ValidationError: If required environment variables are missing or
            if any configuration value fails type validation.

    Example:
        >>> settings = get_settings()
        >>> print(f"Server running on {settings.HOST}:{settings.PORT}")
        Server running on 0.0.0.0:8000
    """
    return Settings()  # type: ignore[call-arg]
