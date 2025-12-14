"""Error response API schemas module.

This module defines Pydantic schemas for error responses across the API.
These schemas provide a standardized format for communicating errors to clients.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ErrorDetail(BaseModel):
    """Detailed error information schema.

    This schema encapsulates the specific details of an error, including
    a machine-readable error code, a human-readable message, and optional
    additional contextual information.

    Attributes:
        code: Machine-readable error code (e.g., "VALIDATION_ERROR", "NOT_FOUND").
        message: Human-readable error message explaining what went wrong.
        details: Optional dictionary containing additional error context or metadata.

    Example:
        >>> error = ErrorDetail(
        ...     code="VALIDATION_ERROR",
        ...     message="Invalid input format",
        ...     details={"field": "file", "issue": "unsupported format"}
        ... )
    """

    code: str = Field(
        ...,
        description="Machine-readable error code",
        examples=["VALIDATION_ERROR"],
    )
    message: str = Field(
        ...,
        description="Human-readable error message",
        examples=["The provided input is invalid"],
    )
    details: dict[str, Any] | None = Field(
        default=None,
        description="Optional additional error context",
        examples=[{"field": "file", "issue": "unsupported file format"}],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": "VALIDATION_ERROR",
                "message": "The provided input is invalid",
                "details": {
                    "field": "file",
                    "issue": "File format not supported. Only MP3, WAV, and M4A are allowed.",
                },
            }
        }
    )


class ErrorResponse(BaseModel):
    """Standard error response schema for API errors.

    This schema provides a consistent structure for all error responses
    returned by the API. It includes detailed error information and a
    timestamp for debugging and logging purposes.

    Attributes:
        error: Detailed error information including code, message, and optional details.
        timestamp: UTC timestamp when the error occurred.

    Example:
        >>> from datetime import datetime
        >>> response = ErrorResponse(
        ...     error=ErrorDetail(
        ...         code="NOT_FOUND",
        ...         message="Resource not found"
        ...     ),
        ...     timestamp=datetime.now()
        ... )
    """

    error: ErrorDetail = Field(
        ...,
        description="Detailed error information",
    )
    timestamp: datetime = Field(
        ...,
        description="UTC timestamp when the error occurred",
        examples=["2025-12-14T10:30:00Z"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "The provided input is invalid",
                    "details": {
                        "field": "file",
                        "issue": "File format not supported. Only MP3, WAV, and M4A are allowed.",
                    },
                },
                "timestamp": "2025-12-14T10:30:00Z",
            }
        }
    )
