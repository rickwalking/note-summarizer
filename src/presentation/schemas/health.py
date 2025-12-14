"""Health check API schemas module.

This module defines Pydantic schemas for health check endpoint responses.
These schemas are used to provide standardized health status information.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Response schema for health check endpoint.

    This schema represents the JSON structure returned by the health check
    endpoint. It provides information about the service's operational status,
    version, environment, and current timestamp.

    Attributes:
        status: Service health status, either "healthy" or "unhealthy".
        version: Current version of the application.
        environment: Deployment environment (e.g., "development", "production").
        timestamp: UTC timestamp when the health check was performed.

    Example:
        >>> response = HealthResponse(
        ...     status="healthy",
        ...     version="1.0.0",
        ...     environment="production",
        ...     timestamp=datetime.now()
        ... )
    """

    status: Literal["healthy", "unhealthy"] = Field(
        ...,
        description="Current health status of the service",
        examples=["healthy"],
    )
    version: str = Field(
        ...,
        description="Current version of the application",
        examples=["1.0.0"],
    )
    environment: str = Field(
        ...,
        description="Deployment environment",
        examples=["production"],
    )
    timestamp: datetime = Field(
        ...,
        description="UTC timestamp when the health check was performed",
        examples=["2025-12-14T10:30:00Z"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "environment": "production",
                "timestamp": "2025-12-14T10:30:00Z",
            }
        }
    )
