"""Domain entities package.

This package contains all domain entities for the Note Summarizer application.
Domain entities represent the core business objects with identity and lifecycle.
"""

from .transcription import Transcription, TranscriptionStatus

__all__ = ["Transcription", "TranscriptionStatus"]
