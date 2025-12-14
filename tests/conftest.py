"""Shared pytest fixtures for Note Summarizer tests.

This module provides common test fixtures that can be reused across
different test modules. It includes fixtures for sample entities,
mock settings, and test data.
"""

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from src.config import Settings
from src.domain.entities.transcription import Transcription, TranscriptionStatus


@pytest.fixture
def sample_audio_content() -> bytes:
    """Provide sample audio content as bytes for testing.

    Returns:
        bytes: A sample byte sequence representing audio data.
    """
    return b"fake audio content for testing purposes"


@pytest.fixture
def sample_transcription() -> Transcription:
    """Provide a sample Transcription entity for testing.

    Returns:
        Transcription: A fully populated transcription entity with test data.
    """
    return Transcription(
        id=uuid4(),
        text="This is a sample transcription text for testing.",
        language="en",
        duration_seconds=120.5,
        status=TranscriptionStatus.COMPLETED,
        file_name="test_audio.mp3",
        file_size_bytes=1024000,
        created_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def mock_settings() -> Settings:
    """Provide mock application settings for testing.

    Returns:
        Settings: A Settings instance with test configuration values.
    """
    return Settings(
        OPENAI_API_KEY="test-api-key-for-testing",
        OPENAI_MODEL="whisper-1",
        MAX_AUDIO_SIZE_MB=25,
        SUPPORTED_FORMATS="mp3,wav,m4a,ogg",
        DEFAULT_LANGUAGE="en",
        LOG_LEVEL="DEBUG",
        API_VERSION="v1",
        ENVIRONMENT="testing",
        HOST="127.0.0.1",
        PORT=8000,
    )


@pytest.fixture
def large_audio_content() -> bytes:
    """Provide audio content that exceeds the maximum size limit.

    Returns:
        bytes: A byte sequence larger than the default 25MB limit.
    """
    # Create content that is 26MB (larger than 25MB limit)
    return b"x" * (26 * 1024 * 1024)


@pytest.fixture
def supported_formats() -> list[str]:
    """Provide a list of supported audio formats for testing.

    Returns:
        list[str]: List of supported audio file extensions.
    """
    return ["mp3", "wav", "m4a", "ogg"]
