"""Transcription API endpoints for Note Summarizer.

This module implements the REST API endpoints for creating and retrieving
audio transcriptions. It handles multipart file uploads, request validation,
and converts between application layer objects and HTTP responses.

The endpoints follow RESTful conventions:
- POST /transcriptions - Create a new transcription from an audio file
- GET /transcriptions/{transcription_id} - Retrieve an existing transcription

Example:
    >>> # Upload an audio file for transcription
    >>> curl -X POST "/transcriptions" \
    ...      -F "audio_file=@recording.mp3" \
    ...      -F "language=en"

    >>> # Retrieve a transcription by ID
    >>> curl "/transcriptions/550e8400-e29b-41d4-a716-446655440000"
"""

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status

from src.application.exceptions import (
    AudioFormatError,
    AudioSizeError,
    TranscriptionError,
    TranscriptionNotFoundError,
)
from src.application.use_cases.create_transcription import (
    CreateTranscriptionRequest,
    CreateTranscriptionUseCase,
)
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.presentation.api.dependencies import (
    get_create_transcription_use_case,
    get_get_transcription_use_case,
)
from src.presentation.schemas.error import ErrorDetail, ErrorResponse
from src.presentation.schemas.transcription import TranscriptionResponse

router = APIRouter(prefix="", tags=["Transcriptions"])


def _create_error_response(
    status_code: int,
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> HTTPException:
    """Create a standardized HTTP exception with error response body.

    This helper function creates an HTTPException with a properly formatted
    ErrorResponse body, ensuring consistent error responses across all endpoints.

    Args:
        status_code: The HTTP status code for the error.
        code: Machine-readable error code (e.g., "AUDIO_FORMAT_ERROR").
        message: Human-readable error message.
        details: Optional dictionary with additional error context.

    Returns:
        HTTPException: The configured exception ready to be raised.
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code=code,
            message=message,
            details=details,
        ),
        timestamp=datetime.utcnow(),
    )
    return HTTPException(
        status_code=status_code,
        detail=error_response.model_dump(mode="json"),
    )


@router.post(
    "/transcriptions",
    response_model=TranscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new transcription",
    description=(
        "Upload an audio file to create a new transcription. "
        "Supported formats include MP3, WAV, and M4A. "
        "The maximum file size is determined by the application configuration."
    ),
    responses={
        201: {
            "description": "Transcription created successfully",
            "model": TranscriptionResponse,
        },
        400: {
            "description": "Invalid audio format or file size exceeded",
            "model": ErrorResponse,
        },
        500: {
            "description": "Transcription service error",
            "model": ErrorResponse,
        },
    },
)
async def create_transcription(
    audio_file: UploadFile,
    language: str | None = Form(
        default=None,
        description="ISO 639-1 language code for transcription hint (e.g., 'en', 'pt')",
        examples=["en", "pt", "es"],
    ),
    use_case: CreateTranscriptionUseCase = Depends(get_create_transcription_use_case),
) -> TranscriptionResponse:
    """Create a new transcription from an uploaded audio file.

    This endpoint accepts an audio file upload via multipart form data and
    creates a transcription using the configured transcription provider.
    The audio file is validated for format and size before processing.

    Args:
        audio_file: The uploaded audio file in multipart form data.
            Supported formats: MP3, WAV, M4A.
        language: Optional ISO 639-1 language code to hint the transcription
            service about the expected language. If not provided, the service
            will attempt automatic language detection.
        use_case: The CreateTranscriptionUseCase instance injected via
            dependency injection.

    Returns:
        TranscriptionResponse: The created transcription with its unique ID,
            transcribed text, detected language, and metadata.

    Raises:
        HTTPException 400: If the audio format is not supported or the file
            size exceeds the maximum allowed limit.
        HTTPException 500: If the transcription service encounters an error
            during processing.

    Example:
        >>> # Using curl
        >>> curl -X POST "http://localhost:8000/transcriptions" \
        ...      -F "audio_file=@meeting.mp3" \
        ...      -F "language=en"

        >>> # Response (201 Created)
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "text": "Hello, this is the transcribed content...",
            "language": "en",
            "duration_seconds": 45.2,
            "file_name": "meeting.mp3",
            "file_size_bytes": 1048576,
            "created_at": "2025-12-14T10:30:00Z"
        }
    """
    try:
        content = await audio_file.read()
        file_size = len(content)
        file_name = audio_file.filename or "unknown"

        request = CreateTranscriptionRequest(
            audio_content=content,
            file_name=file_name,
            file_size_bytes=file_size,
            language=language,
        )

        result = await use_case.execute(request)
        return TranscriptionResponse.from_entity(result)

    except AudioFormatError as error:
        raise _create_error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="AUDIO_FORMAT_ERROR",
            message=error.message,
            details={
                "provided_format": error.format,
                "supported_formats": error.supported_formats,
            },
        ) from error

    except AudioSizeError as error:
        raise _create_error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="AUDIO_SIZE_ERROR",
            message=error.message,
            details={
                "actual_size_mb": error.actual_size_mb,
                "max_size_mb": error.max_size_mb,
            },
        ) from error

    except TranscriptionError as error:
        raise _create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            code="TRANSCRIPTION_ERROR",
            message=error.message,
            details={"reason": error.reason},
        ) from error


@router.get(
    "/transcriptions/{transcription_id}",
    response_model=TranscriptionResponse,
    summary="Retrieve a transcription by ID",
    description=(
        "Retrieve an existing transcription using its unique identifier. "
        "Returns the full transcription details including the transcribed text."
    ),
    responses={
        200: {
            "description": "Transcription retrieved successfully",
            "model": TranscriptionResponse,
        },
        404: {
            "description": "Transcription not found",
            "model": ErrorResponse,
        },
    },
)
async def get_transcription(
    transcription_id: str,
    use_case: GetTranscriptionUseCase = Depends(get_get_transcription_use_case),
) -> TranscriptionResponse:
    """Retrieve an existing transcription by its unique identifier.

    This endpoint fetches a previously created transcription from the
    repository using its unique ID. If the transcription does not exist,
    a 404 error is returned.

    Args:
        transcription_id: The unique identifier (UUID) of the transcription
            to retrieve.
        use_case: The GetTranscriptionUseCase instance injected via
            dependency injection.

    Returns:
        TranscriptionResponse: The transcription details including the
            transcribed text, detected language, and metadata.

    Raises:
        HTTPException 404: If no transcription exists with the provided ID.

    Example:
        >>> # Using curl
        >>> curl "http://localhost:8000/transcriptions/550e8400-e29b-41d4-a716-446655440000"

        >>> # Response (200 OK)
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "text": "Hello, this is the transcribed content...",
            "language": "en",
            "duration_seconds": 45.2,
            "file_name": "meeting.mp3",
            "file_size_bytes": 1048576,
            "created_at": "2025-12-14T10:30:00Z"
        }

        >>> # Error Response (404 Not Found)
        {
            "error": {
                "code": "TRANSCRIPTION_NOT_FOUND",
                "message": "Transcription with ID 'invalid-id' not found",
                "details": {"transcription_id": "invalid-id"}
            },
            "timestamp": "2025-12-14T10:30:00Z"
        }
    """
    try:
        result = await use_case.execute(transcription_id)
        return TranscriptionResponse.from_entity(result)

    except TranscriptionNotFoundError as error:
        raise _create_error_response(
            status_code=status.HTTP_404_NOT_FOUND,
            code="TRANSCRIPTION_NOT_FOUND",
            message=error.message,
            details={"transcription_id": error.transcription_id},
        ) from error
