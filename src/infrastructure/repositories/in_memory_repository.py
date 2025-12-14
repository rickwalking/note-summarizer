"""In-memory implementation of the transcription repository.

This module provides a simple in-memory storage implementation of the
TranscriptionRepository interface. It's designed for MVP and testing purposes,
and will be replaced with a PostgreSQL implementation in production.
"""

import threading

from src.domain.entities.transcription import Transcription
from src.domain.interfaces.transcription_repository import TranscriptionRepository


class InMemoryTranscriptionRepository(TranscriptionRepository):
    """Thread-safe in-memory implementation of TranscriptionRepository.

    This repository stores transcriptions in memory using a dictionary.
    It implements thread-safety using a lock to prevent race conditions
    during concurrent access. This implementation is suitable for MVP,
    development, and testing purposes.

    The storage will be lost when the application restarts, as data is
    only maintained in memory.

    Attributes:
        _storage: Dictionary mapping transcription IDs (as strings) to
            Transcription entities.
        _lock: Threading lock to ensure thread-safe operations on the
            storage dictionary.

    Example:
        >>> repository = InMemoryTranscriptionRepository()
        >>> transcription = Transcription.create(
        ...     text="Sample transcription",
        ...     language="en",
        ...     duration_seconds=10.5,
        ...     file_name="audio.mp3",
        ...     file_size_bytes=1024
        ... )
        >>> transcription_id = await repository.save(transcription)
        >>> retrieved = await repository.find_by_id(transcription_id)
        >>> retrieved.text
        'Sample transcription'
    """

    def __init__(self) -> None:
        """Initialize the in-memory repository with empty storage and a lock."""
        self._storage: dict[str, Transcription] = {}
        self._lock = threading.Lock()

    async def save(self, transcription: Transcription) -> str:
        """Save a transcription entity to in-memory storage.

        This method stores the transcription using its UUID as a string key.
        The operation is thread-safe, protected by a lock.

        Args:
            transcription: The Transcription entity to persist in memory.

        Returns:
            str: The unique identifier of the saved transcription as a string.

        Example:
            >>> transcription = Transcription.create(...)
            >>> transcription_id = await repository.save(transcription)
            >>> print(transcription_id)
            '123e4567-e89b-12d3-a456-426614174000'
        """
        transcription_id = str(transcription.id)

        with self._lock:
            self._storage[transcription_id] = transcription

        return transcription_id

    async def find_by_id(self, transcription_id: str) -> Transcription | None:
        """Retrieve a transcription entity by its unique identifier.

        This method performs a thread-safe lookup in the in-memory storage.
        If the transcription is not found, it returns None.

        Args:
            transcription_id: The unique identifier of the transcription
                as a string.

        Returns:
            Transcription | None: The transcription entity if found in
                storage, None otherwise.

        Example:
            >>> transcription = await repository.find_by_id("some-uuid")
            >>> if transcription:
            ...     print(transcription.text)
            ... else:
            ...     print("Not found")
        """
        with self._lock:
            return self._storage.get(transcription_id)
