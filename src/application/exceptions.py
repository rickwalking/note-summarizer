"""Application layer exceptions for Note Summarizer.

This module defines custom exception classes for the application layer,
providing specific error types for various failure scenarios in the
transcription and summarization workflow.

The exception hierarchy follows clean architecture principles, isolating
application-specific errors from domain and infrastructure concerns.

Exception Hierarchy:
    ApplicationError (base)
    ├── AudioFormatError
    ├── AudioSizeError
    ├── TranscriptionError
    └── TranscriptionNotFoundError

Example:
    >>> from src.application.exceptions import AudioFormatError
    >>> raise AudioFormatError("mp4", ["mp3", "wav"])
    AudioFormatError: Unsupported audio format 'mp4'. Supported formats: mp3, wav
"""


class ApplicationError(Exception):
    """Base exception class for all application layer errors.

    This serves as the parent class for all custom exceptions in the
    application layer. It provides a consistent interface for error
    handling and allows catching all application-specific errors
    with a single except clause.

    Attributes:
        message (str): Human-readable error message describing the failure.

    Example:
        >>> try:
        ...     raise ApplicationError("Something went wrong")
        ... except ApplicationError as e:
        ...     print(e.message)
        Something went wrong
    """

    def __init__(self, message: str) -> None:
        """Initialize the application error with a message.

        Args:
            message (str): Descriptive error message.
        """
        self.message = message
        super().__init__(self.message)


class AudioFormatError(ApplicationError):
    """Exception raised when an unsupported audio format is provided.

    This error occurs when a user attempts to upload or process an audio
    file with a format that is not supported by the transcription service.

    Attributes:
        format (str): The unsupported format that was provided.
        supported_formats (list[str]): List of formats that are supported.

    Example:
        >>> raise AudioFormatError("mp4", ["mp3", "wav", "m4a"])
        AudioFormatError: Unsupported audio format 'mp4'. Supported formats: mp3, wav, m4a
    """

    def __init__(self, format: str, supported_formats: list[str]) -> None:
        """Initialize the audio format error.

        Args:
            format (str): The unsupported audio format extension.
            supported_formats (list[str]): List of supported format extensions.
        """
        self.format = format
        self.supported_formats = supported_formats
        formats_str = ", ".join(supported_formats)
        message = (
            f"Unsupported audio format '{format}'. "
            f"Supported formats: {formats_str}"
        )
        super().__init__(message)


class AudioSizeError(ApplicationError):
    """Exception raised when an audio file exceeds the maximum allowed size.

    This error occurs when a user attempts to upload an audio file that
    is larger than the configured maximum file size limit.

    Attributes:
        actual_size_mb (float): The actual size of the file in megabytes.
        max_size_mb (int): The maximum allowed size in megabytes.

    Example:
        >>> raise AudioSizeError(30.5, 25)
        AudioSizeError: Audio file size (30.50 MB) exceeds maximum allowed size (25 MB)
    """

    def __init__(self, actual_size_mb: float, max_size_mb: int) -> None:
        """Initialize the audio size error.

        Args:
            actual_size_mb (float): The actual file size in megabytes.
            max_size_mb (int): The maximum allowed size in megabytes.
        """
        self.actual_size_mb = actual_size_mb
        self.max_size_mb = max_size_mb
        message = (
            f"Audio file size ({actual_size_mb:.2f} MB) exceeds "
            f"maximum allowed size ({max_size_mb} MB)"
        )
        super().__init__(message)


class TranscriptionError(ApplicationError):
    """Exception raised when the LLM transcription service fails.

    This error occurs when the transcription service encounters an error
    during the audio-to-text conversion process. This could be due to
    API failures, network issues, or service-side problems.

    Attributes:
        reason (str): Detailed reason for the transcription failure.
        original_error (Exception | None): The original exception if available.

    Example:
        >>> try:
        ...     # API call fails
        ...     pass
        ... except Exception as e:
        ...     raise TranscriptionError("API timeout", e)
        TranscriptionError: Transcription failed: API timeout
    """

    def __init__(
        self,
        reason: str,
        original_error: Exception | None = None
    ) -> None:
        """Initialize the transcription error.

        Args:
            reason (str): Description of why the transcription failed.
            original_error (Exception | None): The underlying exception that
                caused this error, if any. Defaults to None.
        """
        self.reason = reason
        self.original_error = original_error
        message = f"Transcription failed: {reason}"
        super().__init__(message)


class TranscriptionNotFoundError(ApplicationError):
    """Exception raised when a requested transcription does not exist.

    This error occurs when attempting to retrieve a transcription using
    an ID that does not exist in the repository. This typically happens
    when the user provides an invalid or expired transcription ID.

    Attributes:
        transcription_id (str): The ID that was not found.

    Example:
        >>> raise TranscriptionNotFoundError("abc123")
        TranscriptionNotFoundError: Transcription with ID 'abc123' not found
    """

    def __init__(self, transcription_id: str) -> None:
        """Initialize the transcription not found error.

        Args:
            transcription_id (str): The ID of the transcription that was
                not found in the repository.
        """
        self.transcription_id = transcription_id
        message = f"Transcription with ID '{transcription_id}' not found"
        super().__init__(message)
