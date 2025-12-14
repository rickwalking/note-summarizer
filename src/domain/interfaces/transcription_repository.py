"""Transcription repository interface for domain layer."""

from abc import ABC, abstractmethod

from src.domain.entities.transcription import Transcription


class TranscriptionRepository(ABC):
    """Abstract base class for transcription repository.

    This interface defines the contract for persisting and retrieving
    transcription entities. Implementations should handle the storage
    mechanism details while maintaining consistency with the domain model.
    """

    @abstractmethod
    async def save(self, transcription: Transcription) -> str:
        """Save a transcription entity to the repository.

        Args:
            transcription: The Transcription entity to persist.

        Returns:
            str: The unique identifier of the saved transcription.

        Raises:
            Exception: If the transcription cannot be saved.
        """
        pass

    @abstractmethod
    async def find_by_id(self, transcription_id: str) -> Transcription | None:
        """Retrieve a transcription entity by its unique identifier.

        Args:
            transcription_id: The unique identifier of the transcription.

        Returns:
            Transcription | None: The transcription entity if found,
                None otherwise.

        Raises:
            Exception: If there is an error accessing the repository.
        """
        pass
