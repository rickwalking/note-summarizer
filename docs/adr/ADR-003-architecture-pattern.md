# ADR-003: Architecture Pattern Selection

## Status

**Accepted**

## Date

2024-12-14

## Context

Speech AI needs to define the software architecture pattern for the Note Summarizer application. The architecture must support maintainability, testability, and the ability to swap implementations (e.g., different LLM providers or databases) without affecting business logic.

### Requirements

1. **Maintainability**: Code should be easy to understand and modify
2. **Testability**: Business logic should be testable in isolation
3. **Flexibility**: Easy to swap external dependencies (LLM provider, database)
4. **Separation of Concerns**: Clear boundaries between layers
5. **Clean Code**: Follow SOLID principles

## Decision Drivers

- Need to potentially switch LLM providers in the future
- Database implementation may change (in-memory → PostgreSQL)
- Business logic should be framework-agnostic
- Team should be able to work on different layers independently

## Considered Options

### Option 1: Clean Architecture

**Pros:**
- Clear separation between business logic and external concerns
- Framework-independent business rules
- Easy to test each layer in isolation
- Supports dependency inversion
- Well-documented pattern with strong community support

**Cons:**
- More initial setup and boilerplate
- Can feel like overkill for simple applications
- Learning curve for developers unfamiliar with the pattern

### Option 2: MVC (Model-View-Controller)

**Pros:**
- Simple and well-understood
- Less boilerplate code
- Fast initial development
- Widely taught and documented

**Cons:**
- Controllers often become bloated
- Harder to test business logic in isolation
- Tight coupling between layers
- Difficult to swap implementations

### Option 3: Hexagonal Architecture (Ports and Adapters)

**Pros:**
- Similar benefits to Clean Architecture
- Focus on ports (interfaces) and adapters (implementations)
- Good for applications with multiple external integrations

**Cons:**
- Conceptually similar to Clean Architecture but with different terminology
- Can be confusing which pattern to apply where
- May introduce unnecessary complexity

### Option 4: Simple Layered Architecture

**Pros:**
- Easy to understand
- Minimal setup
- Good for small applications

**Cons:**
- Often leads to anemic domain models
- Tight coupling between layers
- Harder to swap implementations
- Business logic tends to leak into other layers

## Decision

**We will use Clean Architecture as the architectural pattern for Note Summarizer.**

## Rationale

1. **Dependency Inversion**: Clean Architecture enforces dependencies pointing inward, meaning:
   - Business logic doesn't depend on FastAPI
   - Use cases don't know about OpenAI implementation
   - Domain entities are pure Python objects

2. **Swappable Implementations**: The interface-based approach allows:
   - Switching from OpenAI to another transcription provider
   - Moving from in-memory storage to PostgreSQL
   - Replacing the web framework if needed

3. **Testability**: Each layer can be tested independently:
   - Domain entities with unit tests
   - Use cases with mocked interfaces
   - Infrastructure with integration tests
   - API with end-to-end tests

4. **Code Organization**: Clear structure makes it easy to:
   - Find relevant code quickly
   - Understand responsibilities of each component
   - Onboard new team members

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                         │
│                                                                  │
│  Responsibility: Handle HTTP requests, validate input,          │
│                  format responses                                │
│                                                                  │
│  Components: FastAPI routes, Pydantic schemas, Dependencies     │
│                                                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │ calls
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                          │
│                                                                  │
│  Responsibility: Orchestrate use cases, coordinate entities     │
│                  and interfaces                                  │
│                                                                  │
│  Components: Use cases (CreateTranscription, GetTranscription)  │
│                                                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │ uses
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        DOMAIN LAYER                             │
│                                                                  │
│  Responsibility: Define business entities and interfaces        │
│                  (NO external dependencies)                      │
│                                                                  │
│  Components: Transcription entity, TranscriptionProvider        │
│              interface, TranscriptionRepository interface       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                               ▲
                               │ implements
┌─────────────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE LAYER                         │
│                                                                  │
│  Responsibility: Implement interfaces, handle external          │
│                  systems (database, APIs, file system)          │
│                                                                  │
│  Components: OpenAIProvider, InMemoryRepository,                │
│              (future: PostgresRepository)                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Consequences

### Positive

- Business logic is isolated and testable
- Easy to swap LLM providers without changing use cases
- Database can be changed without affecting business logic
- Clear code organization and responsibilities
- Framework changes don't affect core logic

### Negative

- More files and directories to manage
- Initial setup requires more effort
- Simple changes may touch multiple layers
- Team needs to understand the pattern

## Implementation Details

### Directory Structure

```
src/
├── domain/                     # Enterprise Business Rules
│   ├── entities/
│   │   └── transcription.py    # Business objects
│   └── interfaces/
│       ├── transcription_provider.py   # LLM interface
│       └── transcription_repository.py # Storage interface
│
├── application/                # Application Business Rules
│   └── use_cases/
│       ├── create_transcription.py     # Create use case
│       └── get_transcription.py        # Get use case
│
├── infrastructure/             # Interface Adapters
│   ├── llm/
│   │   └── openai_provider.py  # OpenAI implementation
│   └── repositories/
│       └── in_memory_repository.py     # In-memory storage
│
└── presentation/               # Frameworks & Drivers
    ├── api/
    │   └── routes/
    │       └── transcriptions.py       # FastAPI routes
    └── schemas/
        └── transcription.py    # Pydantic schemas
```

### Interface Example

```python
# domain/interfaces/transcription_provider.py
from typing import Protocol
from domain.entities.transcription import TranscriptionResult

class TranscriptionProvider(Protocol):
    """
    Interface for transcription providers.

    Implementations must provide a method to transcribe
    audio content to text.
    """

    def transcribe(
        self,
        audio_content: bytes,
        language: str
    ) -> TranscriptionResult:
        """Transcribe audio content to text."""
        ...
```

### Use Case Example

```python
# application/use_cases/create_transcription.py
from domain.interfaces.transcription_provider import TranscriptionProvider
from domain.interfaces.transcription_repository import TranscriptionRepository

class CreateTranscriptionUseCase:
    """
    Use case for creating a new transcription.

    Coordinates the transcription provider and repository
    to process audio and store the result.
    """

    def __init__(
        self,
        provider: TranscriptionProvider,
        repository: TranscriptionRepository
    ):
        self._provider = provider
        self._repository = repository

    async def execute(
        self,
        audio_content: bytes,
        language: str
    ) -> Transcription:
        """Execute the transcription use case."""
        result = self._provider.transcribe(audio_content, language)
        transcription = Transcription.create(result)
        await self._repository.save(transcription)
        return transcription
```

### Dependency Injection

```python
# presentation/api/dependencies.py
from functools import lru_cache
from infrastructure.llm.openai_provider import OpenAIProvider
from infrastructure.repositories.in_memory_repository import InMemoryRepository
from application.use_cases.create_transcription import CreateTranscriptionUseCase

@lru_cache
def get_transcription_provider():
    return OpenAIProvider()

@lru_cache
def get_transcription_repository():
    return InMemoryRepository()

def get_create_transcription_use_case():
    return CreateTranscriptionUseCase(
        provider=get_transcription_provider(),
        repository=get_transcription_repository()
    )
```

## Testing Strategy

| Layer | Test Type | Approach |
|-------|-----------|----------|
| Domain | Unit | Pure Python tests, no mocks needed |
| Application | Unit | Mock interfaces, test orchestration |
| Infrastructure | Integration | Test against real services (or containers) |
| Presentation | End-to-End | TestClient against full application |

## References

- [Clean Architecture by Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [The Clean Architecture Book](https://www.amazon.com/Clean-Architecture-Craftsmans-Software-Structure/dp/0134494164)
- [Python Clean Architecture Examples](https://github.com/Enforcer/clean-architecture)

## Related Decisions

- [ADR-002: Application Framework Selection](ADR-002-application-framework.md)
- [ADR-005: LLM Provider Selection](ADR-005-llm-provider.md)
