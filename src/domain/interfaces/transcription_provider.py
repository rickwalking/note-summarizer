"""Transcription provider interface for audio transcription services.

This module defines the contract that all audio transcription service providers
must implement. It provides a standardized way to interact with different
transcription backends (e.g., Whisper, Google Speech-to-Text, AWS Transcribe).
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass
class TranscriptionResult:
    """Result of an audio transcription operation.

    Attributes:
        text: The transcribed text from the audio content.
        language: The detected or specified language of the transcription
                 (e.g., 'en', 'pt', 'es'). Uses ISO 639-1 language codes.
        duration_seconds: The duration of the transcribed audio in seconds.
    """
    text: str
    language: str
    duration_seconds: float


class TranscriptionProvider(Protocol):
    """Protocol defining the interface for audio transcription providers.

    This protocol establishes a contract for services that convert audio content
    into text. Implementations can use various transcription engines (local or
    cloud-based) as long as they adhere to this interface.

    Example implementations might include:
    - OpenAI Whisper (local or API)
    - Google Cloud Speech-to-Text
    - AWS Transcribe
    - Azure Speech Services
    """

    def transcribe(
        self,
        audio_content: bytes,
        language: str | None = None
    ) -> TranscriptionResult:
        """Transcribe audio content to text.

        Converts the provided audio data into a text transcription. The method
        accepts raw audio bytes and returns the transcribed text along with
        metadata about the transcription.

        Args:
            audio_content: Raw audio data in bytes. The audio format should be
                          supported by the implementation (commonly WAV, MP3,
                          M4A, FLAC, etc.). Check specific implementation
                          documentation for supported formats.
            language: Optional ISO 639-1 language code (e.g., 'en', 'pt', 'es')
                     to hint or enforce the transcription language. If None,
                     the implementation should attempt to auto-detect the
                     language. Default is None.

        Returns:
            TranscriptionResult: An object containing the transcribed text,
                                detected/specified language, and audio duration.

        Raises:
            ValueError: If the audio content is empty, invalid, or in an
                       unsupported format.
            RuntimeError: If the transcription service is unavailable or
                         encounters an error during processing.
            NotImplementedError: If the implementation doesn't support the
                                requested language or feature.

        Note:
            Implementations should handle audio format detection and conversion
            internally when possible. The method should be idempotent - calling
            it multiple times with the same audio content should produce
            consistent results.
        """
        ...
