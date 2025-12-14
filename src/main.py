"""Main FastAPI application for Note Summarizer.

This module creates and configures the FastAPI application instance for the
Note Summarizer service. It sets up routing, exception handlers, middleware,
and lifecycle events for the audio transcription API.

The application provides:
- RESTful API endpoints for audio transcription
- Health check endpoint for monitoring
- Comprehensive error handling with standardized responses
- OpenAPI documentation (Swagger UI and ReDoc)
- Production-ready configuration with environment-based settings

Example:
    Run the application directly:

    >>> python -m src.main

    Or use uvicorn:

    >>> uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
"""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, RedirectResponse

from src.application.exceptions import (
    AudioFormatError,
    AudioSizeError,
    TranscriptionError,
    TranscriptionNotFoundError,
)
from src.config import get_settings
from src.presentation.api.routes.health import router as health_router
from src.presentation.api.routes.transcriptions import router as transcriptions_router
from src.presentation.schemas.error import ErrorDetail, ErrorResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Get application settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, Any]:
    """Manage application lifespan events.

    This async context manager handles startup and shutdown events for the
    FastAPI application. It logs startup information and performs cleanup
    on shutdown.

    Args:
        app: The FastAPI application instance.

    Yields:
        None: Control flow during the application's running state.

    Example:
        The lifespan is automatically managed by FastAPI:

        >>> app = FastAPI(lifespan=lifespan)
        >>> # Application starts up (logs startup message)
        >>> # Application runs...
        >>> # Application shuts down (cleanup if needed)
    """
    # Startup
    logger.info("=" * 60)
    logger.info("Note Summarizer API - Starting up")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"API Version: {settings.API_VERSION}")
    logger.info(f"Log Level: {settings.LOG_LEVEL}")
    logger.info(f"Host: {settings.HOST}:{settings.PORT}")
    logger.info(f"OpenAI Model: {settings.OPENAI_MODEL}")
    logger.info(f"Max Audio Size: {settings.MAX_AUDIO_SIZE_MB} MB")
    logger.info(f"Supported Formats: {', '.join(settings.supported_formats_list)}")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("Note Summarizer API - Shutting down")


# Create FastAPI application instance
app = FastAPI(
    title="Note Summarizer API",
    description="Audio transcription service using OpenAI Whisper",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# Include API routers
app.include_router(health_router, prefix="/api/v1")
app.include_router(transcriptions_router, prefix="/api/v1")


@app.get(
    "/",
    summary="Root endpoint",
    description="Welcome message with redirect to API documentation",
    tags=["Root"],
    response_class=RedirectResponse,
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
)
async def root() -> RedirectResponse:
    """Root endpoint that redirects to API documentation.

    This endpoint provides a convenient entry point to the API by automatically
    redirecting users to the interactive Swagger UI documentation.

    Returns:
        RedirectResponse: HTTP 307 redirect to /docs.

    Example:
        >>> # Access the root endpoint
        >>> GET /
        >>> # Automatically redirects to /docs
    """
    return RedirectResponse(url="/docs")


# Exception Handlers


@app.exception_handler(AudioFormatError)
async def audio_format_error_handler(
    request: Request,
    exc: AudioFormatError,
) -> JSONResponse:
    """Handle AudioFormatError exceptions.

    Converts AudioFormatError exceptions into standardized HTTP 400 Bad Request
    responses with detailed error information about unsupported audio formats.

    Args:
        request: The incoming HTTP request that caused the exception.
        exc: The AudioFormatError exception instance.

    Returns:
        JSONResponse: HTTP 400 response with error details including the
            provided format and list of supported formats.

    Example:
        When an unsupported audio format is uploaded:

        >>> # User uploads .mp4 file
        >>> # Response (400 Bad Request):
        {
            "error": {
                "code": "AUDIO_FORMAT_ERROR",
                "message": "Unsupported audio format 'mp4'. Supported formats: mp3, wav, m4a",
                "details": {
                    "provided_format": "mp4",
                    "supported_formats": ["mp3", "wav", "m4a"]
                }
            },
            "timestamp": "2025-12-14T10:30:00.000Z"
        }
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="AUDIO_FORMAT_ERROR",
            message=exc.message,
            details={
                "provided_format": exc.format,
                "supported_formats": exc.supported_formats,
            },
        ),
        timestamp=datetime.utcnow(),
    )

    logger.warning(
        f"Audio format error: {exc.message} "
        f"(provided: {exc.format}, supported: {exc.supported_formats})"
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.model_dump(mode="json"),
    )


@app.exception_handler(AudioSizeError)
async def audio_size_error_handler(
    request: Request,
    exc: AudioSizeError,
) -> JSONResponse:
    """Handle AudioSizeError exceptions.

    Converts AudioSizeError exceptions into standardized HTTP 400 Bad Request
    responses with detailed error information about file size limits.

    Args:
        request: The incoming HTTP request that caused the exception.
        exc: The AudioSizeError exception instance.

    Returns:
        JSONResponse: HTTP 400 response with error details including the
            actual file size and maximum allowed size.

    Example:
        When an oversized audio file is uploaded:

        >>> # User uploads 30 MB file (limit is 25 MB)
        >>> # Response (400 Bad Request):
        {
            "error": {
                "code": "AUDIO_SIZE_ERROR",
                "message": "Audio file size (30.50 MB) exceeds maximum allowed size (25 MB)",
                "details": {
                    "actual_size_mb": 30.5,
                    "max_size_mb": 25
                }
            },
            "timestamp": "2025-12-14T10:30:00.000Z"
        }
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="AUDIO_SIZE_ERROR",
            message=exc.message,
            details={
                "actual_size_mb": exc.actual_size_mb,
                "max_size_mb": exc.max_size_mb,
            },
        ),
        timestamp=datetime.utcnow(),
    )

    logger.warning(
        f"Audio size error: {exc.message} "
        f"(actual: {exc.actual_size_mb:.2f} MB, max: {exc.max_size_mb} MB)"
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.model_dump(mode="json"),
    )


@app.exception_handler(TranscriptionError)
async def transcription_error_handler(
    request: Request,
    exc: TranscriptionError,
) -> JSONResponse:
    """Handle TranscriptionError exceptions.

    Converts TranscriptionError exceptions into standardized HTTP 500 Internal
    Server Error responses with detailed error information about transcription
    service failures.

    Args:
        request: The incoming HTTP request that caused the exception.
        exc: The TranscriptionError exception instance.

    Returns:
        JSONResponse: HTTP 500 response with error details including the
            reason for transcription failure.

    Example:
        When the transcription service fails:

        >>> # OpenAI API times out
        >>> # Response (500 Internal Server Error):
        {
            "error": {
                "code": "TRANSCRIPTION_ERROR",
                "message": "Transcription failed: API timeout",
                "details": {
                    "reason": "API timeout"
                }
            },
            "timestamp": "2025-12-14T10:30:00.000Z"
        }
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="TRANSCRIPTION_ERROR",
            message=exc.message,
            details={
                "reason": exc.reason,
            },
        ),
        timestamp=datetime.utcnow(),
    )

    logger.error(
        f"Transcription error: {exc.message} (reason: {exc.reason})",
        exc_info=exc.original_error,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode="json"),
    )


@app.exception_handler(TranscriptionNotFoundError)
async def transcription_not_found_error_handler(
    request: Request,
    exc: TranscriptionNotFoundError,
) -> JSONResponse:
    """Handle TranscriptionNotFoundError exceptions.

    Converts TranscriptionNotFoundError exceptions into standardized HTTP 404
    Not Found responses with detailed error information about the missing
    transcription.

    Args:
        request: The incoming HTTP request that caused the exception.
        exc: The TranscriptionNotFoundError exception instance.

    Returns:
        JSONResponse: HTTP 404 response with error details including the
            transcription ID that was not found.

    Example:
        When a non-existent transcription is requested:

        >>> # User requests invalid ID
        >>> GET /api/v1/transcriptions/invalid-id
        >>> # Response (404 Not Found):
        {
            "error": {
                "code": "TRANSCRIPTION_NOT_FOUND",
                "message": "Transcription with ID 'invalid-id' not found",
                "details": {
                    "transcription_id": "invalid-id"
                }
            },
            "timestamp": "2025-12-14T10:30:00.000Z"
        }
    """
    error_response = ErrorResponse(
        error=ErrorDetail(
            code="TRANSCRIPTION_NOT_FOUND",
            message=exc.message,
            details={
                "transcription_id": exc.transcription_id,
            },
        ),
        timestamp=datetime.utcnow(),
    )

    logger.info(
        f"Transcription not found: ID '{exc.transcription_id}'"
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response.model_dump(mode="json"),
    )


# Application entry point
if __name__ == "__main__":
    import uvicorn

    from src.config import get_settings

    settings = get_settings()

    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
    )
