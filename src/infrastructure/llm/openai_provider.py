"""OpenAI Whisper transcription provider implementation.

This module provides an implementation of the TranscriptionProvider protocol
using OpenAI's Whisper API for audio transcription. It handles API communication,
error handling, and result transformation.
"""

from io import BytesIO
from typing import TYPE_CHECKING, Literal

from openai import OpenAI, OpenAIError

from src.domain.interfaces.transcription_provider import (
    TranscriptionResult,
)

if TYPE_CHECKING:
    from openai.types.audio import TranscriptionVerbose

DEFAULT_MODEL = "whisper-1"
DEFAULT_AUDIO_FILENAME = "audio.mp3"
VERBOSE_JSON_FORMAT: Literal["verbose_json"] = "verbose_json"


class OpenAITranscriptionProvider:
    """OpenAI Whisper implementation of the TranscriptionProvider protocol.

    This class provides audio transcription capabilities using OpenAI's Whisper
    API. It converts audio bytes to text with language detection and duration
    information.

    Attributes:
        _client: The OpenAI API client instance.
        _model: The Whisper model to use for transcription.

    Example:
        >>> provider = OpenAITranscriptionProvider(api_key="sk-...")
        >>> result = provider.transcribe(audio_bytes)
        >>> print(result.text)
        "Hello, this is a transcription."
    """

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL) -> None:
        """Initialize the OpenAI transcription provider.

        Args:
            api_key: The OpenAI API key for authentication.
            model: The Whisper model to use. Defaults to "whisper-1".
        """
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def transcribe(
        self,
        audio_content: bytes,
        language: str | None = None
    ) -> TranscriptionResult:
        """Transcribe audio content to text using OpenAI Whisper.

        Converts the provided audio data into a text transcription using the
        OpenAI Whisper API. The method handles file preparation, API calls,
        and response transformation.

        Args:
            audio_content: Raw audio data in bytes. Supports common formats
                          like MP3, WAV, M4A, FLAC, etc.
            language: Optional ISO 639-1 language code (e.g., 'en', 'pt', 'es')
                     to hint the transcription language. If None, Whisper
                     auto-detects the language.

        Returns:
            TranscriptionResult: An object containing the transcribed text,
                                detected/specified language, and audio duration.

        Raises:
            ValueError: If the audio content is empty or invalid.
            RuntimeError: If the OpenAI API call fails or returns an error.
        """
        if not audio_content:
            raise ValueError("Audio content cannot be empty.")

        file_object = self._prepare_audio_file(audio_content)

        try:
            response = self._call_transcription_api(file_object, language)
            return self._build_result(response)
        except OpenAIError as error:
            raise RuntimeError(
                f"OpenAI transcription failed: {error}"
            ) from error

    def _prepare_audio_file(self, audio_content: bytes) -> BytesIO:
        """Prepare a file-like object from audio bytes.

        Creates a BytesIO object with the required name attribute for the
        OpenAI SDK.

        Args:
            audio_content: Raw audio data in bytes.

        Returns:
            BytesIO: A file-like object ready for the OpenAI API.
        """
        file_object = BytesIO(audio_content)
        file_object.name = DEFAULT_AUDIO_FILENAME
        return file_object

    def _call_transcription_api(
        self,
        file_object: BytesIO,
        language: str | None
    ) -> "TranscriptionVerbose":
        """Call the OpenAI transcription API.

        Makes the API request to OpenAI's audio transcription endpoint with
        the appropriate parameters.

        Args:
            file_object: The prepared audio file object.
            language: Optional language hint for transcription.

        Returns:
            The API response object containing transcription data.
        """
        if language is not None:
            return self._client.audio.transcriptions.create(
                model=self._model,
                file=file_object,
                response_format=VERBOSE_JSON_FORMAT,
                language=language
            )

        return self._client.audio.transcriptions.create(
            model=self._model,
            file=file_object,
            response_format=VERBOSE_JSON_FORMAT
        )

    def _build_result(self, response: "TranscriptionVerbose") -> TranscriptionResult:
        """Build a TranscriptionResult from the API response.

        Extracts relevant fields from the OpenAI API response and constructs
        a standardized TranscriptionResult object.

        Args:
            response: The raw API response from OpenAI.

        Returns:
            TranscriptionResult: The standardized transcription result.
        """
        return TranscriptionResult(
            text=response.text,
            language=response.language,
            duration_seconds=response.duration
        )
