"""Transcription domain entity module.

This module defines the core Transcription entity for the Note Summarizer application.
It represents an audio transcription with all its associated metadata and state.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class TranscriptionStatus(Enum):
    """Enumeration of possible transcription processing states.

    Attributes:
        PENDING: Transcription has been queued but not started.
        PROCESSING: Transcription is currently being processed.
        COMPLETED: Transcription has been successfully completed.
        FAILED: Transcription processing has failed.
    """

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class Transcription:
    """Immutable domain entity representing an audio transcription.

    This entity encapsulates all the essential information about a transcription,
    including its content, metadata, and processing status. Being frozen ensures
    immutability, which is a key principle in domain-driven design.

    Attributes:
        id: Unique identifier for the transcription.
        text: The transcribed text content from the audio.
        language: The language code of the transcription (e.g., 'en', 'pt').
        duration_seconds: Duration of the original audio in seconds.
        status: Current processing status of the transcription.
        file_name: Original name of the audio file.
        file_size_bytes: Size of the original audio file in bytes.
        created_at: UTC timestamp when the transcription was created.
    """

    id: UUID
    text: str
    language: str
    duration_seconds: float
    status: TranscriptionStatus
    file_name: str
    file_size_bytes: int
    created_at: datetime

    @classmethod
    def create(
        cls,
        text: str,
        language: str,
        duration_seconds: float,
        file_name: str,
        file_size_bytes: int,
    ) -> "Transcription":
        """Factory method to create a new Transcription entity.

        This method encapsulates the creation logic, automatically generating
        a unique identifier, setting the creation timestamp, and initializing
        the status to COMPLETED (since transcription is processed synchronously).

        Args:
            text: The transcribed text content from the audio.
            language: The language code of the transcription (e.g., 'en', 'pt').
            duration_seconds: Duration of the original audio in seconds.
            file_name: Original name of the audio file.
            file_size_bytes: Size of the original audio file in bytes.

        Returns:
            A new Transcription instance with generated id, current UTC timestamp,
            and COMPLETED status.

        Example:
            >>> transcription = Transcription.create(
            ...     text="Hello, world!",
            ...     language="en",
            ...     duration_seconds=5.2,
            ...     file_name="recording.mp3",
            ...     file_size_bytes=102400
            ... )
            >>> transcription.status
            <TranscriptionStatus.COMPLETED: 'completed'>
        """
        return cls(
            id=uuid4(),
            text=text,
            language=language,
            duration_seconds=duration_seconds,
            status=TranscriptionStatus.COMPLETED,
            file_name=file_name,
            file_size_bytes=file_size_bytes,
            created_at=datetime.now(timezone.utc),
        )
