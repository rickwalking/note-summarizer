# ADR-005: LLM Provider Selection

## Status

**Accepted**

## Date

2024-12-14

## Context

Speech AI needs to select a Large Language Model (LLM) provider for audio transcription in the Note Summarizer application. The provider must offer reliable speech-to-text capabilities with good accuracy across different languages and audio qualities.

### Requirements

1. **Accuracy**: High-quality transcription results
2. **Language Support**: Support for multiple languages (especially English and Portuguese)
3. **API Availability**: Reliable API with good documentation
4. **Cost**: Reasonable pricing for startup budget
5. **Integration**: Easy to integrate with Python/FastAPI
6. **Audio Format Support**: Handle common audio formats (mp3, wav, m4a)

## Decision Drivers

- Transcription accuracy and reliability
- API ease of use and documentation
- Cost per minute of audio
- Availability and uptime

## Considered Options

### Option 1: OpenAI Whisper API

**Pros:**
- State-of-the-art transcription accuracy
- Supports 98+ languages
- Simple REST API
- Well-documented
- Handles various audio formats
- Automatic language detection
- Timestamps available
- Good noise handling

**Cons:**
- External dependency (third-party service)
- Cost per minute of audio ($0.006/minute)
- 25MB file size limit per request
- Requires API key management

**Pricing**: $0.006 per minute

### Option 2: Google Cloud Speech-to-Text

**Pros:**
- High accuracy
- Multiple recognition models
- Real-time streaming support
- Good language support

**Cons:**
- More complex pricing model
- Requires Google Cloud account setup
- More configuration needed
- Higher learning curve

**Pricing**: $0.006-$0.024 per minute (depending on model)

### Option 3: AWS Transcribe

**Pros:**
- Native AWS integration
- Good accuracy
- Supports custom vocabulary
- Automatic content redaction

**Cons:**
- More complex setup
- Pricing based on seconds
- Results stored in S3
- More AWS-specific code

**Pricing**: $0.024 per minute

### Option 4: Self-hosted Whisper

**Pros:**
- No per-request cost
- Full control over processing
- No external dependencies at runtime
- Data stays on premises

**Cons:**
- Requires GPU infrastructure
- Higher initial setup cost
- Maintenance overhead
- Scaling complexity
- Not practical for this project scope

### Option 5: AssemblyAI

**Pros:**
- Good accuracy
- Easy API
- Additional features (speaker diarization, sentiment)

**Cons:**
- Higher cost than Whisper
- Smaller community
- Less widely adopted

**Pricing**: $0.0125 per minute (plus features)

## Decision

**We will use OpenAI Whisper API as the LLM provider for transcription.**

## Rationale

1. **Best-in-Class Accuracy**: OpenAI Whisper consistently ranks among the most accurate speech-to-text models available, especially for varied audio quality and accents.

2. **Simple Integration**: The API is straightforward to use with minimal setup:
   ```python
   from openai import OpenAI

   client = OpenAI()
   with open("audio.mp3", "rb") as audio_file:
       transcript = client.audio.transcriptions.create(
           model="whisper-1",
           file=audio_file
       )
   ```

3. **Cost-Effective**: At $0.006 per minute, Whisper offers excellent value:
   - 1-hour meeting = ~$0.36
   - 100 hours/month = ~$36

4. **Language Support**: Automatic detection and support for 98+ languages covers all expected use cases.

5. **Reliability**: OpenAI maintains high API availability with good documentation and error handling.

6. **Format Support**: Handles mp3, mp4, mpeg, mpga, m4a, wav, and webm formats natively.

## Consequences

### Positive

- High-accuracy transcriptions out of the box
- Minimal implementation complexity
- Clear and predictable pricing
- Automatic language detection
- Good documentation and community support
- Easy to test with small files

### Negative

- External service dependency
- Network latency for API calls
- 25MB file size limit (requires chunking for large files)
- API key security management required
- Cost scales with usage

## Implementation Details

### Provider Interface

```python
# domain/interfaces/transcription_provider.py
from typing import Protocol
from dataclasses import dataclass

@dataclass
class TranscriptionResult:
    """Result of a transcription operation."""
    text: str
    language: str
    duration_seconds: float

class TranscriptionProvider(Protocol):
    """Interface for transcription providers."""

    def transcribe(
        self,
        audio_content: bytes,
        language: str | None = None
    ) -> TranscriptionResult:
        """
        Transcribe audio content to text.

        Args:
            audio_content: Raw audio bytes
            language: Optional language hint (ISO 639-1)

        Returns:
            TranscriptionResult with text and metadata
        """
        ...
```

### OpenAI Implementation

```python
# infrastructure/llm/openai_provider.py
from openai import OpenAI
from domain.interfaces.transcription_provider import (
    TranscriptionProvider,
    TranscriptionResult
)

class OpenAITranscriptionProvider:
    """OpenAI Whisper implementation of TranscriptionProvider."""

    def __init__(self, api_key: str, model: str = "whisper-1"):
        """
        Initialize the OpenAI provider.

        Args:
            api_key: OpenAI API key
            model: Whisper model to use (default: whisper-1)
        """
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def transcribe(
        self,
        audio_content: bytes,
        language: str | None = None
    ) -> TranscriptionResult:
        """
        Transcribe audio using OpenAI Whisper API.

        Args:
            audio_content: Raw audio bytes
            language: Optional language code (ISO 639-1)

        Returns:
            TranscriptionResult containing transcribed text

        Raises:
            TranscriptionError: If API call fails
        """
        # Create file-like object from bytes
        import io
        audio_file = io.BytesIO(audio_content)
        audio_file.name = "audio.mp3"

        # Call Whisper API
        response = self._client.audio.transcriptions.create(
            model=self._model,
            file=audio_file,
            language=language,
            response_format="verbose_json"
        )

        return TranscriptionResult(
            text=response.text,
            language=response.language,
            duration_seconds=response.duration
        )
```

### Configuration

```python
# Environment variables
OPENAI_API_KEY=sk-...
OPENAI_MODEL=whisper-1
```

### Error Handling

```python
from openai import OpenAIError, RateLimitError, APIError

try:
    result = provider.transcribe(audio_content)
except RateLimitError:
    # Implement exponential backoff
    raise TranscriptionRateLimitError("API rate limit exceeded")
except APIError as e:
    raise TranscriptionError(f"API error: {e.message}")
except OpenAIError as e:
    raise TranscriptionError(f"OpenAI error: {str(e)}")
```

### Cost Estimation

| Usage Scenario | Minutes/Month | Monthly Cost |
|----------------|---------------|--------------|
| Light (10 meetings) | 300 | $1.80 |
| Medium (50 meetings) | 1,500 | $9.00 |
| Heavy (200 meetings) | 6,000 | $36.00 |

*Assuming average meeting duration of 30 minutes*

## Future Considerations

1. **Fallback Provider**: Consider adding a secondary provider (Google Speech-to-Text) for redundancy.

2. **Self-Hosted Option**: If costs become significant at scale, evaluate self-hosted Whisper with GPU infrastructure.

3. **Caching**: Cache transcriptions to avoid re-processing the same audio files.

4. **Chunking**: Implement audio chunking for files larger than 25MB.

## References

- [OpenAI Whisper API Documentation](https://platform.openai.com/docs/guides/speech-to-text)
- [OpenAI Pricing](https://openai.com/pricing)
- [Whisper GitHub Repository](https://github.com/openai/whisper)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

## Related Decisions

- [ADR-002: Application Framework Selection](ADR-002-application-framework.md)
- [ADR-003: Architecture Pattern Selection](ADR-003-architecture-pattern.md)
