"""Presentation layer schemas for the Note Summarizer API.

This module exports all Pydantic models used for request/response validation
and serialization in the API endpoints.
"""

from src.presentation.schemas.health import HealthResponse

__all__ = ["HealthResponse"]
