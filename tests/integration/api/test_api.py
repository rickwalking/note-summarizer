"""Integration tests for Note Summarizer API endpoints.

This module contains integration tests for the FastAPI application endpoints,
including health checks and transcription operations. It uses dependency
overrides to mock external services (OpenAI provider) for testing purposes.
"""

import io
import os
from datetime import datetime
from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

# Set required environment variables before importing the app
os.environ.setdefault("OPENAI_API_KEY", "test-api-key-for-testing")

from src.application.use_cases.create_transcription import CreateTranscriptionUseCase
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.config import get_settings
from src.domain.interfaces.transcription_provider import TranscriptionResult
from src.infrastructure.repositories.in_memory_repository import (
    InMemoryTranscriptionRepository,
)
from src.main import app
from src.presentation.api.dependencies import (
    get_create_transcription_use_case,
    get_get_transcription_use_case,
    get_transcription_provider,
    get_transcription_repository,
)


class TestHealthEndpoint:
    """Test suite for the health check endpoint."""

    def test_health_endpoint_returns_200(self):
        """Test that GET /api/v1/health returns status code 200."""
        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200

    def test_health_endpoint_has_required_fields(self):
        """Test that health endpoint response contains all required fields."""
        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        data = response.json()

        # Check that all required fields are present
        assert "status" in data
        assert "version" in data
        assert "environment" in data
        assert "timestamp" in data

    def test_health_endpoint_returns_healthy_status(self):
        """Test that health endpoint returns 'healthy' status."""
        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "healthy"

    def test_health_endpoint_returns_valid_timestamp(self):
        """Test that health endpoint returns a valid ISO timestamp."""
        client = TestClient(app)
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        data = response.json()

        # Verify timestamp is a valid datetime string
        timestamp = data["timestamp"]
        assert timestamp is not None
        # Should be able to parse the timestamp
        datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


class TestTranscriptionEndpoints:
    """Test suite for transcription endpoints with mocked provider."""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Setup mock provider before each test and cleanup after."""
        # Create a shared repository for all tests
        repository = InMemoryTranscriptionRepository()

        # Create mock provider
        mock_provider = Mock()
        mock_provider.transcribe.return_value = TranscriptionResult(
            text="This is a test transcription.",
            language="en",
            duration_seconds=10.5
        )

        # Create use cases with mocked provider
        settings = get_settings()

        def get_mock_create_use_case():
            return CreateTranscriptionUseCase(
                provider=mock_provider,
                repository=repository,
                max_size_mb=settings.MAX_AUDIO_SIZE_MB,
                supported_formats=settings.supported_formats_list,
            )

        def get_mock_get_use_case():
            return GetTranscriptionUseCase(repository=repository)

        # Override the dependencies
        app.dependency_overrides[get_create_transcription_use_case] = (
            get_mock_create_use_case
        )
        app.dependency_overrides[get_get_transcription_use_case] = get_mock_get_use_case

        # Store mock provider for access in tests
        self.mock_provider = mock_provider

        yield

        # Clean up overrides after test
        app.dependency_overrides.clear()

    def test_create_transcription_with_audio_file(self):
        """Test POST /api/v1/transcriptions with a simple audio file."""
        client = TestClient(app)

        # Create a simple fake audio file
        audio_content = b"fake audio content for testing"
        audio_file = io.BytesIO(audio_content)

        # Send POST request with multipart form data
        response = client.post(
            "/api/v1/transcriptions",
            files={"audio_file": ("test_audio.mp3", audio_file, "audio/mpeg")}
        )

        assert response.status_code == 201
        data = response.json()

        # Verify response structure
        assert "id" in data
        assert "text" in data
        assert "language" in data
        assert "duration_seconds" in data
        assert "status" in data
        assert "file_name" in data
        assert "file_size_bytes" in data
        assert "created_at" in data

        # Verify response values
        assert data["text"] == "This is a test transcription."
        assert data["language"] == "en"
        assert data["duration_seconds"] == 10.5
        assert data["status"] == "completed"
        assert data["file_name"] == "test_audio.mp3"

        # Verify the mock provider was called
        self.mock_provider.transcribe.assert_called_once()

    def test_create_transcription_with_language_hint(self):
        """Test POST /api/v1/transcriptions with language parameter."""
        client = TestClient(app)

        audio_content = b"fake audio content for testing"
        audio_file = io.BytesIO(audio_content)

        # Send POST request with language hint
        response = client.post(
            "/api/v1/transcriptions",
            files={"audio_file": ("test_audio.mp3", audio_file, "audio/mpeg")},
            data={"language": "pt"}
        )

        assert response.status_code == 201

        # Verify the mock provider was called with the language parameter
        # call_args is a tuple of (args, kwargs)
        call_args = self.mock_provider.transcribe.call_args
        # The language is passed as the second positional argument or as a keyword argument
        if len(call_args[0]) > 1:
            # Positional argument
            assert call_args[0][1] == "pt"
        else:
            # Keyword argument
            assert call_args.kwargs.get("language") == "pt"

    def test_get_transcription_returns_404_for_nonexistent_id(self):
        """Test GET /api/v1/transcriptions/{id} returns 404 for non-existent ID."""
        client = TestClient(app)

        # Generate a random UUID that doesn't exist
        nonexistent_id = str(uuid4())

        response = client.get(f"/api/v1/transcriptions/{nonexistent_id}")

        assert response.status_code == 404
        data = response.json()

        # HTTPException wraps the error in a 'detail' key
        assert "detail" in data
        error_data = data["detail"]

        # Verify error response structure
        assert "error" in error_data
        assert "timestamp" in error_data
        assert error_data["error"]["code"] == "TRANSCRIPTION_NOT_FOUND"
        assert nonexistent_id in error_data["error"]["message"]

    def test_get_transcription_returns_transcription_after_creation(self):
        """Test GET /api/v1/transcriptions/{id} returns transcription after creation."""
        client = TestClient(app)

        # First, create a transcription
        audio_content = b"fake audio content for testing"
        audio_file = io.BytesIO(audio_content)

        create_response = client.post(
            "/api/v1/transcriptions",
            files={"audio_file": ("test_audio.mp3", audio_file, "audio/mpeg")}
        )

        assert create_response.status_code == 201
        created_data = create_response.json()
        transcription_id = created_data["id"]

        # Now retrieve the transcription by ID
        get_response = client.get(f"/api/v1/transcriptions/{transcription_id}")

        assert get_response.status_code == 200
        retrieved_data = get_response.json()

        # Verify the retrieved data matches the created data
        assert retrieved_data["id"] == created_data["id"]
        assert retrieved_data["text"] == created_data["text"]
        assert retrieved_data["language"] == created_data["language"]
        assert retrieved_data["duration_seconds"] == created_data["duration_seconds"]
        assert retrieved_data["status"] == created_data["status"]
        assert retrieved_data["file_name"] == created_data["file_name"]

    def test_create_transcription_with_unsupported_format(self):
        """Test POST /api/v1/transcriptions with unsupported audio format."""
        client = TestClient(app)

        # Create a fake audio file with unsupported extension
        audio_content = b"fake video content"
        audio_file = io.BytesIO(audio_content)

        response = client.post(
            "/api/v1/transcriptions",
            files={"audio_file": ("test_video.mp4", audio_file, "video/mp4")}
        )

        # Should return 400 Bad Request for unsupported format
        assert response.status_code == 400
        data = response.json()

        # HTTPException wraps the error in a 'detail' key
        assert "detail" in data
        error_data = data["detail"]

        assert "error" in error_data
        assert error_data["error"]["code"] == "AUDIO_FORMAT_ERROR"

    def test_create_transcription_with_oversized_file(self):
        """Test POST /api/v1/transcriptions with file exceeding size limit."""
        client = TestClient(app)

        # Create a fake audio file that exceeds the size limit (default is 25 MB)
        # We'll create a 26 MB file
        audio_content = b"x" * (26 * 1024 * 1024)
        audio_file = io.BytesIO(audio_content)

        response = client.post(
            "/api/v1/transcriptions",
            files={"audio_file": ("large_audio.mp3", audio_file, "audio/mpeg")}
        )

        # Should return 400 Bad Request for oversized file
        assert response.status_code == 400
        data = response.json()

        # HTTPException wraps the error in a 'detail' key
        assert "detail" in data
        error_data = data["detail"]

        assert "error" in error_data
        assert error_data["error"]["code"] == "AUDIO_SIZE_ERROR"


class TestRootEndpoint:
    """Test suite for root endpoint."""

    def test_root_redirects_to_docs(self):
        """Test that root endpoint redirects to /docs."""
        client = TestClient(app)

        # Use allow_redirects=False to check the redirect status
        response = client.get("/", follow_redirects=False)

        assert response.status_code == 307
        assert response.headers["location"] == "/docs"
