"""Health check endpoint for the Note Summarizer API.

This module provides a health check endpoint that returns the current status,
version, and environment information of the API. It's used for monitoring,
load balancer health checks, and deployment verification.
"""

from datetime import datetime

from fastapi import APIRouter, Depends

from src.config import Settings, get_settings
from src.presentation.schemas.health import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns the current health status of the API service",
    status_code=200
)
async def health_check(
    settings: Settings = Depends(get_settings)
) -> HealthResponse:
    """Check the health status of the API.

    This endpoint provides information about the API's operational status,
    including the current version, deployment environment, and timestamp.
    It can be used by monitoring tools, load balancers, and orchestration
    systems to verify that the service is running correctly.

    Args:
        settings: Application settings injected via dependency injection.

    Returns:
        HealthResponse: Health status information including:
            - status: Always "healthy" when the endpoint is accessible
            - version: The current API version from configuration
            - environment: The deployment environment (development, staging, production)
            - timestamp: Current UTC timestamp when the check was performed

    Example:
        >>> GET /health
        {
            "status": "healthy",
            "version": "v1",
            "environment": "development",
            "timestamp": "2025-12-14T12:00:00.000Z"
        }
    """
    return HealthResponse(
        status="healthy",
        version=settings.API_VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.utcnow()
    )
