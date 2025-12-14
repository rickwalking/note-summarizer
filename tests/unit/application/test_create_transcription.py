"""Unit tests for the CreateTranscriptionUseCase.

This module contains tests for the create transcription use case,
verifying successful transcription creation and proper error handling
for various failure scenarios.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from src.application.exceptions import (
    AudioFormatError,
    AudioSizeError,
    TranscriptionError,
)
from src.application.use_cases.create_transcription import (
    CreateTranscriptionRequest,
    CreateTranscriptionUseCase,
)
from src.domain.entities.transcription import TranscriptionStatus
from src.domain.interfaces.transcription_provider import TranscriptionResult


class TestCreateTranscriptionUseCase:
    """Test suite for CreateTranscriptionUseCase."""

    @pytest.fixture
    def mock_provider(self) -> MagicMock:
        """Create a mock transcription provider.

        Returns:
            MagicMock: A mock provider with transcribe method.
        """
        provider = MagicMock()
        provider.transcribe.return_value = TranscriptionResult(
            text="Transcribed text content",
            language="en",
            duration_seconds=120.5,
        )
        return provider

    @pytest.fixture
    def mock_repository(self) -> AsyncMock:
        """Create a mock transcription repository.

        Returns:
            AsyncMock: A mock repository with async save method.
        """
        repository = AsyncMock()
        repository.save.return_value = "test-uuid-string"
        return repository

    @pytest.fixture
    def use_case(
        self,
        mock_provider: MagicMock,
        mock_repository: AsyncMock,
    ) -> CreateTranscriptionUseCase:
        """Create a CreateTranscriptionUseCase with mocked dependencies.

        Args:
            mock_provider: Mock transcription provider.
            mock_repository: Mock transcription repository.

        Returns:
            CreateTranscriptionUseCase: Use case instance with mocked dependencies.
        """
        return CreateTranscriptionUseCase(
            provider=mock_provider,
            repository=mock_repository,
            max_size_mb=25,
            supported_formats=["mp3", "wav", "m4a", "ogg"],
        )

    @pytest.fixture
    def valid_request(self, sample_audio_content: bytes) -> CreateTranscriptionRequest:
        """Create a valid transcription request.

        Args:
            sample_audio_content: Sample audio bytes from conftest.

        Returns:
            CreateTranscriptionRequest: A valid request for testing.
        """
        return CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=1024000,
            language="en",
        )

    @pytest.mark.asyncio
    async def test_execute_creates_transcription_successfully(
        self,
        use_case: CreateTranscriptionUseCase,
        mock_provider: MagicMock,
        mock_repository: AsyncMock,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() successfully creates a transcription."""
        result = await use_case.execute(valid_request)

        assert result.text == "Transcribed text content"
        assert result.language == "en"
        assert result.duration_seconds == 120.5
        assert result.status == TranscriptionStatus.COMPLETED
        assert result.file_name == "recording.mp3"
        assert result.file_size_bytes == 1024000

    @pytest.mark.asyncio
    async def test_execute_calls_provider_with_audio_content(
        self,
        use_case: CreateTranscriptionUseCase,
        mock_provider: MagicMock,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() calls the provider with correct audio content."""
        await use_case.execute(valid_request)

        mock_provider.transcribe.assert_called_once_with(
            valid_request.audio_content,
            valid_request.language,
        )

    @pytest.mark.asyncio
    async def test_execute_saves_transcription_to_repository(
        self,
        use_case: CreateTranscriptionUseCase,
        mock_repository: AsyncMock,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() saves the transcription to the repository."""
        await use_case.execute(valid_request)

        mock_repository.save.assert_called_once()
        saved_transcription = mock_repository.save.call_args[0][0]
        assert saved_transcription.text == "Transcribed text content"

    @pytest.mark.asyncio
    async def test_execute_raises_audio_format_error_for_unsupported_format(
        self,
        use_case: CreateTranscriptionUseCase,
        sample_audio_content: bytes,
    ) -> None:
        """Test that execute() raises AudioFormatError for unsupported formats."""
        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.exe",
            file_size_bytes=1024,
        )

        with pytest.raises(AudioFormatError) as exc_info:
            await use_case.execute(request)

        assert exc_info.value.format == "exe"
        assert exc_info.value.supported_formats == ["mp3", "wav", "m4a", "ogg"]

    @pytest.mark.asyncio
    async def test_execute_raises_audio_format_error_for_file_without_extension(
        self,
        use_case: CreateTranscriptionUseCase,
        sample_audio_content: bytes,
    ) -> None:
        """Test that execute() raises AudioFormatError for files without extension."""
        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording",
            file_size_bytes=1024,
        )

        with pytest.raises(AudioFormatError) as exc_info:
            await use_case.execute(request)

        assert exc_info.value.format == ""

    @pytest.mark.asyncio
    async def test_execute_raises_audio_size_error_when_file_exceeds_maximum_size(
        self,
        use_case: CreateTranscriptionUseCase,
        large_audio_content: bytes,
    ) -> None:
        """Test that execute() raises AudioSizeError when file exceeds max size."""
        # File size is 26MB, max allowed is 25MB
        file_size_bytes = len(large_audio_content)
        request = CreateTranscriptionRequest(
            audio_content=large_audio_content,
            file_name="large_recording.mp3",
            file_size_bytes=file_size_bytes,
        )

        with pytest.raises(AudioSizeError) as exc_info:
            await use_case.execute(request)

        assert exc_info.value.max_size_mb == 25
        assert exc_info.value.actual_size_mb > 25

    @pytest.mark.asyncio
    async def test_execute_raises_audio_size_error_with_correct_actual_size(
        self,
        use_case: CreateTranscriptionUseCase,
        sample_audio_content: bytes,
    ) -> None:
        """Test that AudioSizeError contains the correct actual file size."""
        # 30MB file
        file_size_bytes = 30 * 1024 * 1024
        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=file_size_bytes,
        )

        with pytest.raises(AudioSizeError) as exc_info:
            await use_case.execute(request)

        assert exc_info.value.actual_size_mb == 30.0

    @pytest.mark.asyncio
    async def test_execute_raises_transcription_error_when_provider_fails(
        self,
        mock_provider: MagicMock,
        mock_repository: AsyncMock,
        sample_audio_content: bytes,
    ) -> None:
        """Test that execute() raises TranscriptionError when provider fails."""
        mock_provider.transcribe.side_effect = RuntimeError("API connection failed")

        use_case = CreateTranscriptionUseCase(
            provider=mock_provider,
            repository=mock_repository,
            max_size_mb=25,
            supported_formats=["mp3", "wav", "m4a", "ogg"],
        )

        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=1024,
        )

        with pytest.raises(TranscriptionError) as exc_info:
            await use_case.execute(request)

        assert "API connection failed" in exc_info.value.reason
        assert exc_info.value.original_error is not None

    @pytest.mark.asyncio
    async def test_execute_raises_transcription_error_preserving_original_exception(
        self,
        mock_provider: MagicMock,
        mock_repository: AsyncMock,
        sample_audio_content: bytes,
    ) -> None:
        """Test that TranscriptionError preserves the original exception."""
        original_error = ValueError("Invalid audio format")
        mock_provider.transcribe.side_effect = original_error

        use_case = CreateTranscriptionUseCase(
            provider=mock_provider,
            repository=mock_repository,
            max_size_mb=25,
            supported_formats=["mp3", "wav", "m4a", "ogg"],
        )

        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=1024,
        )

        with pytest.raises(TranscriptionError) as exc_info:
            await use_case.execute(request)

        assert exc_info.value.original_error is original_error

    @pytest.mark.asyncio
    async def test_execute_does_not_call_provider_when_format_is_invalid(
        self,
        use_case: CreateTranscriptionUseCase,
        mock_provider: MagicMock,
        sample_audio_content: bytes,
    ) -> None:
        """Test that provider is not called when audio format is invalid."""
        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.pdf",
            file_size_bytes=1024,
        )

        with pytest.raises(AudioFormatError):
            await use_case.execute(request)

        mock_provider.transcribe.assert_not_called()

    @pytest.mark.asyncio
    async def test_execute_does_not_call_provider_when_file_size_exceeds_limit(
        self,
        use_case: CreateTranscriptionUseCase,
        mock_provider: MagicMock,
        sample_audio_content: bytes,
    ) -> None:
        """Test that provider is not called when file size exceeds limit."""
        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=30 * 1024 * 1024,  # 30MB
        )

        with pytest.raises(AudioSizeError):
            await use_case.execute(request)

        mock_provider.transcribe.assert_not_called()

    @pytest.mark.asyncio
    async def test_execute_does_not_save_when_provider_fails(
        self,
        mock_provider: MagicMock,
        mock_repository: AsyncMock,
        sample_audio_content: bytes,
    ) -> None:
        """Test that transcription is not saved when provider fails."""
        mock_provider.transcribe.side_effect = RuntimeError("Provider error")

        use_case = CreateTranscriptionUseCase(
            provider=mock_provider,
            repository=mock_repository,
            max_size_mb=25,
            supported_formats=["mp3", "wav", "m4a", "ogg"],
        )

        request = CreateTranscriptionRequest(
            audio_content=sample_audio_content,
            file_name="recording.mp3",
            file_size_bytes=1024,
        )

        with pytest.raises(TranscriptionError):
            await use_case.execute(request)

        mock_repository.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_execute_handles_uppercase_file_extension(
        self,
        use_case: CreateTranscriptionUseCase,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() handles uppercase file extensions correctly."""
        request = CreateTranscriptionRequest(
            audio_content=valid_request.audio_content,
            file_name="recording.MP3",
            file_size_bytes=valid_request.file_size_bytes,
        )

        result = await use_case.execute(request)

        assert result.status == TranscriptionStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_execute_handles_mixed_case_file_extension(
        self,
        use_case: CreateTranscriptionUseCase,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() handles mixed case file extensions correctly."""
        request = CreateTranscriptionRequest(
            audio_content=valid_request.audio_content,
            file_name="recording.Mp3",
            file_size_bytes=valid_request.file_size_bytes,
        )

        result = await use_case.execute(request)

        assert result.status == TranscriptionStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_execute_handles_file_with_multiple_dots_in_name(
        self,
        use_case: CreateTranscriptionUseCase,
        valid_request: CreateTranscriptionRequest,
    ) -> None:
        """Test that execute() correctly extracts extension from files with multiple dots."""
        request = CreateTranscriptionRequest(
            audio_content=valid_request.audio_content,
            file_name="my.audio.file.recording.mp3",
            file_size_bytes=valid_request.file_size_bytes,
        )

        result = await use_case.execute(request)

        assert result.status == TranscriptionStatus.COMPLETED
        assert result.file_name == "my.audio.file.recording.mp3"
