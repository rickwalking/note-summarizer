"""Unit tests for the InMemoryTranscriptionRepository.

This module contains tests for the in-memory repository implementation,
verifying correct storage, retrieval, and handling of transcription entities.
"""

import pytest

from src.domain.entities.transcription import Transcription
from src.infrastructure.repositories.in_memory_repository import (
    InMemoryTranscriptionRepository,
)


class TestInMemoryTranscriptionRepository:
    """Test suite for InMemoryTranscriptionRepository."""

    @pytest.fixture
    def repository(self) -> InMemoryTranscriptionRepository:
        """Create a fresh InMemoryTranscriptionRepository instance.

        Returns:
            InMemoryTranscriptionRepository: A new empty repository instance.
        """
        return InMemoryTranscriptionRepository()

    @pytest.mark.asyncio
    async def test_save_stores_transcription_in_repository(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that save() stores the transcription in the repository."""
        transcription_id = await repository.save(sample_transcription)

        # Verify internal storage contains the transcription
        assert transcription_id in repository._storage
        assert repository._storage[transcription_id] == sample_transcription

    @pytest.mark.asyncio
    async def test_save_returns_transcription_id_as_string(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that save() returns the transcription ID as a string."""
        transcription_id = await repository.save(sample_transcription)

        assert isinstance(transcription_id, str)
        assert transcription_id == str(sample_transcription.id)

    @pytest.mark.asyncio
    async def test_find_by_id_returns_stored_transcription(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that find_by_id() returns the stored transcription."""
        transcription_id = await repository.save(sample_transcription)

        result = await repository.find_by_id(transcription_id)

        assert result == sample_transcription

    @pytest.mark.asyncio
    async def test_find_by_id_returns_none_for_non_existent_id(
        self,
        repository: InMemoryTranscriptionRepository,
    ) -> None:
        """Test that find_by_id() returns None for non-existent ID."""
        result = await repository.find_by_id("non-existent-id")

        assert result is None

    @pytest.mark.asyncio
    async def test_find_by_id_returns_none_for_empty_repository(
        self,
        repository: InMemoryTranscriptionRepository,
    ) -> None:
        """Test that find_by_id() returns None when repository is empty."""
        result = await repository.find_by_id("any-id")

        assert result is None

    @pytest.mark.asyncio
    async def test_save_multiple_transcriptions(
        self,
        repository: InMemoryTranscriptionRepository,
    ) -> None:
        """Test that multiple transcriptions can be saved and retrieved."""
        transcription1 = Transcription.create(
            text="First transcription",
            language="en",
            duration_seconds=60.0,
            file_name="audio1.mp3",
            file_size_bytes=1024,
        )
        transcription2 = Transcription.create(
            text="Second transcription",
            language="pt",
            duration_seconds=120.0,
            file_name="audio2.mp3",
            file_size_bytes=2048,
        )

        id1 = await repository.save(transcription1)
        id2 = await repository.save(transcription2)

        result1 = await repository.find_by_id(id1)
        result2 = await repository.find_by_id(id2)

        assert result1 == transcription1
        assert result2 == transcription2
        assert result1 != result2

    @pytest.mark.asyncio
    async def test_save_overwrites_existing_transcription_with_same_id(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that saving with same ID overwrites the existing transcription."""
        # Save original transcription
        transcription_id = await repository.save(sample_transcription)

        # Create a new transcription with different data but same ID
        # (This simulates an update scenario)
        new_transcription = Transcription(
            id=sample_transcription.id,
            text="Updated transcription text",
            language="pt",
            duration_seconds=90.0,
            status=sample_transcription.status,
            file_name="updated.mp3",
            file_size_bytes=5000,
            created_at=sample_transcription.created_at,
        )

        # Save the new transcription with same ID
        await repository.save(new_transcription)

        result = await repository.find_by_id(transcription_id)

        assert result == new_transcription
        assert result.text == "Updated transcription text"

    @pytest.mark.asyncio
    async def test_repository_starts_with_empty_storage(
        self,
        repository: InMemoryTranscriptionRepository,
    ) -> None:
        """Test that a new repository starts with empty storage."""
        assert len(repository._storage) == 0

    @pytest.mark.asyncio
    async def test_find_by_id_returns_correct_transcription_among_many(
        self,
        repository: InMemoryTranscriptionRepository,
    ) -> None:
        """Test that find_by_id() returns the correct transcription among many."""
        transcriptions = []
        for i in range(5):
            t = Transcription.create(
                text=f"Transcription {i}",
                language="en",
                duration_seconds=float(i * 10),
                file_name=f"audio{i}.mp3",
                file_size_bytes=1024 * (i + 1),
            )
            transcriptions.append(t)
            await repository.save(t)

        # Retrieve the middle transcription
        target = transcriptions[2]
        result = await repository.find_by_id(str(target.id))

        assert result == target
        assert result.text == "Transcription 2"

    @pytest.mark.asyncio
    async def test_find_by_id_with_uuid_format(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that find_by_id() works with UUID string format."""
        transcription_id = await repository.save(sample_transcription)

        # Verify the ID is in UUID format
        assert "-" in transcription_id

        result = await repository.find_by_id(transcription_id)

        assert result is not None
        assert result.id == sample_transcription.id

    @pytest.mark.asyncio
    async def test_repository_preserves_all_transcription_fields(
        self,
        repository: InMemoryTranscriptionRepository,
        sample_transcription: Transcription,
    ) -> None:
        """Test that all transcription fields are preserved after save/retrieve."""
        transcription_id = await repository.save(sample_transcription)
        result = await repository.find_by_id(transcription_id)

        assert result is not None
        assert result.id == sample_transcription.id
        assert result.text == sample_transcription.text
        assert result.language == sample_transcription.language
        assert result.duration_seconds == sample_transcription.duration_seconds
        assert result.status == sample_transcription.status
        assert result.file_name == sample_transcription.file_name
        assert result.file_size_bytes == sample_transcription.file_size_bytes
        assert result.created_at == sample_transcription.created_at
