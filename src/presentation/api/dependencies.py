"""Dependency injection setup for Note Summarizer application.

This module implements the dependency injection pattern for the Note Summarizer
application using FastAPI's dependency injection system with functools.lru_cache
for singleton instances.

The dependency injection pattern provides several benefits:
- Decoupling: Components depend on abstractions, not concrete implementations
- Testability: Dependencies can be easily mocked or replaced in tests
- Flexibility: Different implementations can be swapped without changing code
- Lifecycle Management: Singleton pattern ensures consistent state across requests

Architecture:
    The dependencies are organized in three layers:

    1. Infrastructure Layer (Cached Singletons):
       - TranscriptionProvider: Manages API connections to external services
       - TranscriptionRepository: Handles data persistence and retrieval
       These are cached with @lru_cache to create singleton instances that
       persist across requests, ensuring efficient resource usage.

    2. Application Layer (Request-scoped):
       - Use Cases: Orchestrate business logic using repositories and providers
       These are NOT cached, allowing fresh instances per request while reusing
       the underlying infrastructure components.

Example:
    FastAPI automatically injects dependencies when defined as function parameters:

    >>> from fastapi import Depends
    >>> @app.post("/transcriptions")
    >>> async def create_transcription(
    ...     use_case: CreateTranscriptionUseCase = Depends(get_create_transcription_use_case)
    ... ):
    ...     return await use_case.execute(request)

Note:
    The @lru_cache decorator is used for infrastructure components to ensure:
    - Single instance per application lifecycle (singleton pattern)
    - Efficient resource usage (API clients, repositories)
    - Consistent state across all requests

    Use cases are NOT cached because:
    - They contain no internal state
    - They should get fresh instances but reuse cached dependencies
    - This allows flexibility for testing and different configurations
"""

from functools import lru_cache

from src.application.use_cases.create_transcription import CreateTranscriptionUseCase
from src.application.use_cases.get_transcription import GetTranscriptionUseCase
from src.config import get_settings
from src.infrastructure.llm.openai_provider import OpenAITranscriptionProvider
from src.infrastructure.repositories.in_memory_repository import (
    InMemoryTranscriptionRepository,
)


@lru_cache
def get_transcription_provider() -> OpenAITranscriptionProvider:
    """Get or create the singleton OpenAI transcription provider.

    This function creates and caches a single instance of the OpenAI transcription
    provider for the application's lifetime. The provider manages the OpenAI API
    client connection and should be reused across requests for efficiency.

    The @lru_cache decorator ensures that:
    - Only one provider instance is created
    - The OpenAI API client is initialized once
    - API credentials are loaded from settings only once

    Returns:
        OpenAITranscriptionProvider: Cached singleton instance of the transcription
            provider configured with API credentials and model settings.

    Example:
        >>> provider = get_transcription_provider()
        >>> result = provider.transcribe(audio_bytes)
        >>> # Subsequent calls return the same instance
        >>> same_provider = get_transcription_provider()
        >>> assert provider is same_provider
    """
    settings = get_settings()
    return OpenAITranscriptionProvider(
        api_key=settings.OPENAI_API_KEY,
        model=settings.OPENAI_MODEL
    )


@lru_cache
def get_transcription_repository() -> InMemoryTranscriptionRepository:
    """Get or create the singleton in-memory transcription repository.

    This function creates and caches a single instance of the in-memory repository
    for the application's lifetime. Using a singleton ensures that all parts of
    the application share the same in-memory storage, maintaining data consistency.

    The @lru_cache decorator ensures that:
    - Only one repository instance exists
    - All use cases share the same in-memory storage
    - Transcriptions remain accessible across different requests

    Returns:
        InMemoryTranscriptionRepository: Cached singleton instance of the
            transcription repository with thread-safe in-memory storage.

    Note:
        In production, this will be replaced with a PostgreSQL repository.
        The singleton pattern is particularly important for the in-memory
        implementation to maintain state across requests.

    Example:
        >>> repo = get_transcription_repository()
        >>> await repo.save(transcription)
        >>> # Subsequent calls return the same instance with same storage
        >>> same_repo = get_transcription_repository()
        >>> assert repo is same_repo
    """
    return InMemoryTranscriptionRepository()


def get_create_transcription_use_case() -> CreateTranscriptionUseCase:
    """Get a new instance of the create transcription use case.

    This function creates a new CreateTranscriptionUseCase instance for each call,
    injecting the cached singleton dependencies (provider and repository). The use
    case itself is not cached because it contains no state and should be flexible
    for testing and different configurations.

    The function configures the use case with:
    - Singleton transcription provider (for API calls)
    - Singleton repository (for data persistence)
    - Application settings (file size limits, supported formats)

    Returns:
        CreateTranscriptionUseCase: A new instance of the use case configured
            with singleton dependencies and current application settings.

    Note:
        While the use case instance is new, it reuses the cached provider and
        repository instances. This pattern allows:
        - Easy mocking in tests by overriding this function
        - Flexibility to change use case configuration without affecting singletons
        - Clean separation between stateless logic and stateful resources

    Example:
        >>> use_case = get_create_transcription_use_case()
        >>> request = CreateTranscriptionRequest(...)
        >>> transcription = await use_case.execute(request)
    """
    settings = get_settings()
    return CreateTranscriptionUseCase(
        provider=get_transcription_provider(),
        repository=get_transcription_repository(),
        max_size_mb=settings.MAX_AUDIO_SIZE_MB,
        supported_formats=settings.supported_formats_list
    )


def get_get_transcription_use_case() -> GetTranscriptionUseCase:
    """Get a new instance of the get transcription use case.

    This function creates a new GetTranscriptionUseCase instance for each call,
    injecting the cached singleton repository. The use case itself is not cached
    because it contains no state and should be flexible for testing.

    Returns:
        GetTranscriptionUseCase: A new instance of the use case configured
            with the singleton repository dependency.

    Note:
        This use case only depends on the repository, not the provider, since
        it only retrieves existing transcriptions without performing any
        transcription operations.

    Example:
        >>> use_case = get_get_transcription_use_case()
        >>> transcription = await use_case.execute(transcription_id)
        >>> print(transcription.text)
    """
    return GetTranscriptionUseCase(
        repository=get_transcription_repository()
    )
