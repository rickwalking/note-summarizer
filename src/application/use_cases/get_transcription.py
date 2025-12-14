"""Get Transcription use case module.

This module implements the use case for retrieving an existing transcription
from the repository. It follows clean architecture principles by coordinating
between the domain layer (entities and repositories) and the application layer.

The use case handles the business logic of fetching a transcription by its ID
and raising appropriate errors when the transcription is not found.
"""

from src.application.exceptions import TranscriptionNotFoundError
from src.domain.entities.transcription import Transcription
from src.domain.interfaces.transcription_repository import TranscriptionRepository


class GetTranscriptionUseCase:
    """Use case for retrieving a transcription by its unique identifier.

    This use case encapsulates the business logic for fetching an existing
    transcription from the repository. It ensures proper error handling when
    a transcription is not found and maintains clean separation between
    application logic and infrastructure concerns.

    Attributes:
        repository (TranscriptionRepository): The repository implementation
            used for accessing persisted transcriptions.

    Example:
        >>> repository = InMemoryTranscriptionRepository()
        >>> use_case = GetTranscriptionUseCase(repository)
        >>> transcription = await use_case.execute("123e4567-e89b-12d3-a456-426614174000")
        >>> print(transcription.text)
        "This is the transcribed text."
    """

    def __init__(self, repository: TranscriptionRepository) -> None:
        """Initialize the use case with a transcription repository.

        Args:
            repository (TranscriptionRepository): The repository implementation
                to use for retrieving transcriptions. This follows dependency
                inversion principle by depending on the abstract interface
                rather than a concrete implementation.
        """
        self.repository = repository

    async def execute(self, transcription_id: str) -> Transcription:
        """Retrieve a transcription by its unique identifier.

        This method fetches a transcription from the repository using the
        provided ID. If the transcription does not exist, it raises a
        TranscriptionNotFoundError to signal that the requested resource
        could not be found.

        Args:
            transcription_id (str): The unique identifier of the transcription
                to retrieve. This should be a valid UUID string.

        Returns:
            Transcription: The transcription entity if found.

        Raises:
            TranscriptionNotFoundError: If no transcription exists with the
                provided ID in the repository.

        Example:
            >>> transcription = await use_case.execute("abc123")
            >>> print(f"Found transcription: {transcription.file_name}")
            Found transcription: meeting_notes.mp3

            >>> # When transcription doesn't exist
            >>> await use_case.execute("nonexistent-id")
            TranscriptionNotFoundError: Transcription with ID 'nonexistent-id' not found
        """
        transcription = await self.repository.find_by_id(transcription_id)

        if transcription is None:
            raise TranscriptionNotFoundError(transcription_id)

        return transcription
