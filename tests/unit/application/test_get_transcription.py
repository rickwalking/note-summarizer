"""Unit tests for the GetTranscriptionUseCase.

This module contains tests for the get transcription use case,
verifying successful transcription retrieval and proper error handling
when transcriptions are not found.
"""

from unittest.mock import AsyncMock

import pytest

from src.application.exceptions import TranscriptionNotFoundError
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.domain.entities.transcription import Transcription


class TestGetTranscriptionUseCase:
    """Test suite for GetTranscriptionUseCase."""

    @pytest.fixture
    def mock_repository(self) -> AsyncMock:
        """Create a mock transcription repository.

        Returns:
            AsyncMock: A mock repository with async find_by_id method.
        """
        return AsyncMock()

    @pytest.fixture
    def use_case(self, mock_repository: AsyncMock) -> GetTranscriptionUseCase:
        """Create a GetTranscriptionUseCase with mocked repository.

        Args:
            mock_repository: Mock transcription repository.

        Returns:
            GetTranscriptionUseCase: Use case instance with mocked repository.
        """
        return GetTranscriptionUseCase(repository=mock_repository)

    @pytest.mark.asyncio
    async def test_execute_returns_transcription_when_found(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
        sample_transcription: Transcription,
    ) -> None:
        """Test that execute() returns transcription when it exists."""
        transcription_id = str(sample_transcription.id)
        mock_repository.find_by_id.return_value = sample_transcription

        result = await use_case.execute(transcription_id)

        assert result == sample_transcription
        mock_repository.find_by_id.assert_called_once_with(transcription_id)

    @pytest.mark.asyncio
    async def test_execute_raises_not_found_error_when_transcription_does_not_exist(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that execute() raises TranscriptionNotFoundError when not found."""
        transcription_id = "non-existent-id"
        mock_repository.find_by_id.return_value = None

        with pytest.raises(TranscriptionNotFoundError) as exc_info:
            await use_case.execute(transcription_id)

        assert exc_info.value.transcription_id == transcription_id

    @pytest.mark.asyncio
    async def test_execute_calls_repository_with_correct_id(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
        sample_transcription: Transcription,
    ) -> None:
        """Test that execute() calls repository.find_by_id with the correct ID."""
        transcription_id = "test-uuid-12345"
        mock_repository.find_by_id.return_value = sample_transcription

        await use_case.execute(transcription_id)

        mock_repository.find_by_id.assert_called_once_with(transcription_id)

    @pytest.mark.asyncio
    async def test_execute_error_message_contains_transcription_id(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that TranscriptionNotFoundError message contains the ID."""
        transcription_id = "specific-missing-id-xyz"
        mock_repository.find_by_id.return_value = None

        with pytest.raises(TranscriptionNotFoundError) as exc_info:
            await use_case.execute(transcription_id)

        assert transcription_id in exc_info.value.message

    @pytest.mark.asyncio
    async def test_execute_returns_transcription_with_all_fields_intact(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
        sample_transcription: Transcription,
    ) -> None:
        """Test that execute() returns transcription with all fields preserved."""
        transcription_id = str(sample_transcription.id)
        mock_repository.find_by_id.return_value = sample_transcription

        result = await use_case.execute(transcription_id)

        assert result.id == sample_transcription.id
        assert result.text == sample_transcription.text
        assert result.language == sample_transcription.language
        assert result.duration_seconds == sample_transcription.duration_seconds
        assert result.status == sample_transcription.status
        assert result.file_name == sample_transcription.file_name
        assert result.file_size_bytes == sample_transcription.file_size_bytes
        assert result.created_at == sample_transcription.created_at

    @pytest.mark.asyncio
    async def test_execute_handles_empty_string_id(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that execute() raises error for empty string ID."""
        mock_repository.find_by_id.return_value = None

        with pytest.raises(TranscriptionNotFoundError) as exc_info:
            await use_case.execute("")

        assert exc_info.value.transcription_id == ""

    @pytest.mark.asyncio
    async def test_execute_handles_uuid_format_id(
        self,
        use_case: GetTranscriptionUseCase,
        mock_repository: AsyncMock,
        sample_transcription: Transcription,
    ) -> None:
        """Test that execute() handles standard UUID format IDs."""
        uuid_id = "123e4567-e89b-12d3-a456-426614174000"
        mock_repository.find_by_id.return_value = sample_transcription

        result = await use_case.execute(uuid_id)

        assert result == sample_transcription
        mock_repository.find_by_id.assert_called_once_with(uuid_id)

    @pytest.mark.asyncio
    async def test_repository_is_stored_as_instance_attribute(
        self,
        mock_repository: AsyncMock,
    ) -> None:
        """Test that repository is properly stored as instance attribute."""
        use_case = GetTranscriptionUseCase(repository=mock_repository)

        assert use_case.repository is mock_repository
