"""Unit tests for the Transcription domain entity.

This module contains tests for the Transcription entity class,
verifying the creation behavior, field initialization, and
default values.
"""

from datetime import datetime, timezone
from uuid import UUID

import pytest

from src.domain.entities.transcription import Transcription, TranscriptionStatus


class TestTranscriptionCreate:
    """Test suite for Transcription.create() factory method."""

    def test_create_generates_uuid_for_transcription_id(self) -> None:
        """Test that Transcription.create() generates a valid UUID."""
        transcription = Transcription.create(
            text="Sample transcription text",
            language="en",
            duration_seconds=60.0,
            file_name="audio.mp3",
            file_size_bytes=1024,
        )

        assert isinstance(transcription.id, UUID)

    def test_create_sets_text_field_correctly(self) -> None:
        """Test that Transcription.create() sets the text field correctly."""
        expected_text = "This is the transcribed audio content."

        transcription = Transcription.create(
            text=expected_text,
            language="en",
            duration_seconds=45.5,
            file_name="recording.mp3",
            file_size_bytes=2048,
        )

        assert transcription.text == expected_text

    def test_create_sets_language_field_correctly(self) -> None:
        """Test that Transcription.create() sets the language field correctly."""
        expected_language = "pt"

        transcription = Transcription.create(
            text="Texto de transcrição em português.",
            language=expected_language,
            duration_seconds=30.0,
            file_name="gravacao.mp3",
            file_size_bytes=1500,
        )

        assert transcription.language == expected_language

    def test_create_sets_duration_seconds_correctly(self) -> None:
        """Test that Transcription.create() sets the duration_seconds field correctly."""
        expected_duration = 123.45

        transcription = Transcription.create(
            text="Sample text",
            language="en",
            duration_seconds=expected_duration,
            file_name="audio.mp3",
            file_size_bytes=1024,
        )

        assert transcription.duration_seconds == expected_duration

    def test_create_sets_file_name_correctly(self) -> None:
        """Test that Transcription.create() sets the file_name field correctly."""
        expected_file_name = "meeting_notes_2024.mp3"

        transcription = Transcription.create(
            text="Meeting transcript",
            language="en",
            duration_seconds=3600.0,
            file_name=expected_file_name,
            file_size_bytes=10240,
        )

        assert transcription.file_name == expected_file_name

    def test_create_sets_file_size_bytes_correctly(self) -> None:
        """Test that Transcription.create() sets the file_size_bytes field correctly."""
        expected_file_size = 5242880

        transcription = Transcription.create(
            text="Transcription text",
            language="en",
            duration_seconds=180.0,
            file_name="audio.wav",
            file_size_bytes=expected_file_size,
        )

        assert transcription.file_size_bytes == expected_file_size

    def test_create_sets_status_to_completed_by_default(self) -> None:
        """Test that Transcription.create() sets status to COMPLETED by default."""
        transcription = Transcription.create(
            text="Sample transcription",
            language="en",
            duration_seconds=60.0,
            file_name="audio.mp3",
            file_size_bytes=1024,
        )

        assert transcription.status == TranscriptionStatus.COMPLETED

    def test_create_sets_created_at_to_current_utc_time(self) -> None:
        """Test that Transcription.create() sets created_at to current UTC time."""
        before_creation = datetime.now(timezone.utc)

        transcription = Transcription.create(
            text="Sample transcription",
            language="en",
            duration_seconds=60.0,
            file_name="audio.mp3",
            file_size_bytes=1024,
        )

        after_creation = datetime.now(timezone.utc)

        assert before_creation <= transcription.created_at <= after_creation
        assert transcription.created_at.tzinfo == timezone.utc

    def test_create_generates_unique_uuid_for_each_call(self) -> None:
        """Test that each call to Transcription.create() generates a unique UUID."""
        transcription1 = Transcription.create(
            text="First transcription",
            language="en",
            duration_seconds=60.0,
            file_name="audio1.mp3",
            file_size_bytes=1024,
        )

        transcription2 = Transcription.create(
            text="Second transcription",
            language="en",
            duration_seconds=60.0,
            file_name="audio2.mp3",
            file_size_bytes=1024,
        )

        assert transcription1.id != transcription2.id


class TestTranscriptionStatus:
    """Test suite for TranscriptionStatus enumeration."""

    def test_pending_status_has_correct_value(self) -> None:
        """Test that PENDING status has the correct string value."""
        assert TranscriptionStatus.PENDING.value == "pending"

    def test_processing_status_has_correct_value(self) -> None:
        """Test that PROCESSING status has the correct string value."""
        assert TranscriptionStatus.PROCESSING.value == "processing"

    def test_completed_status_has_correct_value(self) -> None:
        """Test that COMPLETED status has the correct string value."""
        assert TranscriptionStatus.COMPLETED.value == "completed"

    def test_failed_status_has_correct_value(self) -> None:
        """Test that FAILED status has the correct string value."""
        assert TranscriptionStatus.FAILED.value == "failed"


class TestTranscriptionImmutability:
    """Test suite for Transcription entity immutability."""

    def test_transcription_is_frozen_dataclass(self) -> None:
        """Test that Transcription entity cannot be modified after creation."""
        transcription = Transcription.create(
            text="Original text",
            language="en",
            duration_seconds=60.0,
            file_name="audio.mp3",
            file_size_bytes=1024,
        )

        with pytest.raises(AttributeError):
            transcription.text = "Modified text"  # type: ignore
