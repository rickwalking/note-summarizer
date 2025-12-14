"""Create transcription use case for Note Summarizer.

This module implements the use case for creating audio transcriptions.
It orchestrates the validation, transcription, and persistence of audio
content following clean architecture principles.

The use case validates the input audio file format and size before
delegating to the transcription provider, then persists the result
using the repository.

Example:
    >>> use_case = CreateTranscriptionUseCase(
    ...     provider=whisper_provider,
    ...     repository=transcription_repo,
    ...     max_size_mb=25,
    ...     supported_formats=["mp3", "wav", "m4a"]
    ... )
    >>> request = CreateTranscriptionRequest(
    ...     audio_content=audio_bytes,
    ...     file_name="recording.mp3",
    ...     file_size_bytes=1024000
    ... )
    >>> transcription = await use_case.execute(request)
"""

from dataclasses import dataclass

from src.application.exceptions import (
    AudioFormatError,
    AudioSizeError,
    TranscriptionError,
)
from src.domain.entities.transcription import Transcription
from src.domain.interfaces.transcription_provider import (
    TranscriptionProvider,
    TranscriptionResult,
)
from src.domain.interfaces.transcription_repository import TranscriptionRepository


@dataclass
class CreateTranscriptionRequest:
    """Request data for creating a transcription.

    This dataclass encapsulates all the input data required to create
    a new transcription from an audio file.

    Attributes:
        audio_content: Raw audio data in bytes.
        file_name: Original name of the audio file including extension.
        file_size_bytes: Size of the audio file in bytes.
        language: Optional ISO 639-1 language code for transcription hint.
    """

    audio_content: bytes
    file_name: str
    file_size_bytes: int
    language: str | None = None


class CreateTranscriptionUseCase:
    """Use case for creating audio transcriptions.

    This class orchestrates the complete workflow for transcribing audio:
    1. Validates the audio format against supported formats
    2. Validates the file size against the maximum allowed size
    3. Delegates transcription to the provider
    4. Creates a domain entity from the result
    5. Persists the transcription to the repository

    The use case follows the single responsibility principle by focusing
    solely on the transcription creation workflow while delegating
    specific responsibilities to injected dependencies.

    Attributes:
        _provider: The transcription service provider.
        _repository: The transcription persistence repository.
        _max_size_mb: Maximum allowed file size in megabytes.
        _supported_formats: List of supported audio file extensions.

    Example:
        >>> use_case = CreateTranscriptionUseCase(
        ...     provider=whisper_provider,
        ...     repository=transcription_repo,
        ...     max_size_mb=25,
        ...     supported_formats=["mp3", "wav", "m4a"]
        ... )
        >>> request = CreateTranscriptionRequest(
        ...     audio_content=audio_bytes,
        ...     file_name="recording.mp3",
        ...     file_size_bytes=1024000
        ... )
        >>> transcription = await use_case.execute(request)
    """

    def __init__(
        self,
        provider: TranscriptionProvider,
        repository: TranscriptionRepository,
        max_size_mb: int,
        supported_formats: list[str],
    ) -> None:
        """Initialize the create transcription use case.

        Args:
            provider: The transcription service provider that performs
                the actual audio-to-text conversion.
            repository: The repository for persisting transcription entities.
            max_size_mb: Maximum allowed audio file size in megabytes.
            supported_formats: List of supported audio file extensions
                (without dots, e.g., ["mp3", "wav", "m4a"]).
        """
        self._provider = provider
        self._repository = repository
        self._max_size_mb = max_size_mb
        self._supported_formats = supported_formats

    async def execute(self, request: CreateTranscriptionRequest) -> Transcription:
        """Execute the transcription creation workflow.

        This method orchestrates the complete transcription process:
        validating inputs, calling the transcription provider, creating
        the domain entity, and persisting the result.

        Args:
            request: The transcription request containing audio content
                and metadata.

        Returns:
            The created and persisted Transcription entity.

        Raises:
            AudioFormatError: If the audio file format is not supported.
            AudioSizeError: If the audio file exceeds the maximum size.
            TranscriptionError: If the transcription provider fails.
        """
        self._validate_format(request.file_name)
        self._validate_size(request.file_size_bytes)

        result = self._transcribe_audio(request)
        transcription = self._create_entity(request, result)
        await self._repository.save(transcription)

        return transcription

    def _validate_format(self, file_name: str) -> None:
        """Validate that the audio file format is supported.

        Extracts the file extension and checks it against the list
        of supported formats.

        Args:
            file_name: The name of the audio file including extension.

        Raises:
            AudioFormatError: If the file format is not in the
                supported formats list.
        """
        extension = self._get_file_extension(file_name)
        if extension not in self._supported_formats:
            raise AudioFormatError(extension, self._supported_formats)

    def _validate_size(self, size_bytes: int) -> None:
        """Validate that the audio file size is within limits.

        Converts the size to megabytes and compares against the
        maximum allowed size.

        Args:
            size_bytes: The size of the audio file in bytes.

        Raises:
            AudioSizeError: If the file size exceeds the maximum
                allowed size.
        """
        bytes_per_mb = 1024 * 1024
        max_size_bytes = self._max_size_mb * bytes_per_mb
        if size_bytes > max_size_bytes:
            actual_size_mb = size_bytes / bytes_per_mb
            raise AudioSizeError(actual_size_mb, self._max_size_mb)

    def _get_file_extension(self, file_name: str) -> str:
        """Extract the file extension from a file name.

        Handles file names with multiple dots by extracting only
        the final extension. Returns lowercase for case-insensitive
        comparison.

        Args:
            file_name: The name of the file including extension.

        Returns:
            The lowercase file extension without the dot.
            Returns empty string if no extension is found.

        Example:
            >>> self._get_file_extension("audio.mp3")
            'mp3'
            >>> self._get_file_extension("my.audio.file.wav")
            'wav'
        """
        if "." not in file_name:
            return ""
        return file_name.rsplit(".", 1)[-1].lower()

    def _transcribe_audio(
        self,
        request: CreateTranscriptionRequest
    ) -> TranscriptionResult:
        """Transcribe the audio content using the provider.

        Delegates the actual transcription work to the injected
        provider and wraps any errors in a TranscriptionError.

        Args:
            request: The transcription request containing audio content.

        Returns:
            The transcription result from the provider.

        Raises:
            TranscriptionError: If the provider fails to transcribe
                the audio content.
        """
        try:
            return self._provider.transcribe(
                request.audio_content,
                request.language
            )
        except Exception as error:
            raise TranscriptionError(str(error), error) from error

    def _create_entity(
        self,
        request: CreateTranscriptionRequest,
        result: TranscriptionResult
    ) -> Transcription:
        """Create a Transcription entity from the provider result.

        Combines the original request metadata with the transcription
        result to create a complete domain entity.

        Args:
            request: The original transcription request with file metadata.
            result: The transcription result from the provider.

        Returns:
            A new Transcription domain entity with all metadata populated.
        """
        return Transcription.create(
            text=result.text,
            language=result.language,
            duration_seconds=result.duration_seconds,
            file_name=request.file_name,
            file_size_bytes=request.file_size_bytes,
        )
