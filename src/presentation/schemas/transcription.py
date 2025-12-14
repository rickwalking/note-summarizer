"""Transcription API schemas module.

This module defines Pydantic schemas for transcription-related API responses.
These schemas handle serialization and validation for the presentation layer.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.domain.entities.transcription import Transcription


class TranscriptionResponse(BaseModel):
    """Response schema for transcription data.

    This schema represents the JSON structure returned by the API when
    providing transcription information. It converts the domain entity
    into a format suitable for API responses.

    Attributes:
        id: Unique identifier for the transcription (UUID as string).
        status: Current processing status (pending, processing, completed, failed).
        text: The transcribed text content from the audio.
        language: The language code of the transcription (e.g., 'en', 'pt').
        duration_seconds: Duration of the original audio in seconds.
        file_name: Original name of the audio file.
        file_size_bytes: Size of the original audio file in bytes.
        created_at: UTC timestamp when the transcription was created.

    Example:
        >>> response = TranscriptionResponse(
        ...     id="550e8400-e29b-41d4-a716-446655440000",
        ...     status="completed",
        ...     text="Hello, world!",
        ...     language="en",
        ...     duration_seconds=5.2,
        ...     file_name="recording.mp3",
        ...     file_size_bytes=102400,
        ...     created_at=datetime.now()
        ... )
    """

    id: str = Field(
        ...,
        description="Unique identifier for the transcription",
        examples=["550e8400-e29b-41d4-a716-446655440000"],
    )
    status: str = Field(
        ...,
        description="Current processing status",
        examples=["completed"],
    )
    text: str = Field(
        ...,
        description="The transcribed text content from the audio",
        examples=["This is a sample transcription of the audio file."],
    )
    language: str = Field(
        ...,
        description="Language code of the transcription",
        examples=["en"],
    )
    duration_seconds: float = Field(
        ...,
        description="Duration of the original audio in seconds",
        examples=[45.2],
        gt=0,
    )
    file_name: str = Field(
        ...,
        description="Original name of the audio file",
        examples=["meeting_recording.mp3"],
    )
    file_size_bytes: int = Field(
        ...,
        description="Size of the original audio file in bytes",
        examples=[1048576],
        gt=0,
    )
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the transcription was created",
        examples=["2025-12-14T10:30:00Z"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "text": "This is a sample transcription of the audio file. It contains the full text extracted from the audio recording.",
                "language": "en",
                "duration_seconds": 45.2,
                "file_name": "meeting_recording.mp3",
                "file_size_bytes": 1048576,
                "created_at": "2025-12-14T10:30:00Z",
            }
        }
    )

    @classmethod
    def from_entity(cls, transcription: Transcription) -> "TranscriptionResponse":
        """Convert a Transcription domain entity to a response schema.

        This class method serves as a mapper between the domain layer and
        the presentation layer, transforming the domain entity into the
        appropriate API response format.

        Args:
            transcription: The Transcription domain entity to convert.

        Returns:
            A TranscriptionResponse instance with data from the entity.

        Example:
            >>> from src.domain.entities.transcription import Transcription
            >>> entity = Transcription.create(
            ...     text="Hello, world!",
            ...     language="en",
            ...     duration_seconds=5.2,
            ...     file_name="recording.mp3",
            ...     file_size_bytes=102400
            ... )
            >>> response = TranscriptionResponse.from_entity(entity)
            >>> response.status
            'completed'
        """
        return cls(
            id=str(transcription.id),
            status=transcription.status.value,
            text=transcription.text,
            language=transcription.language,
            duration_seconds=transcription.duration_seconds,
            file_name=transcription.file_name,
            file_size_bytes=transcription.file_size_bytes,
            created_at=transcription.created_at,
        )
