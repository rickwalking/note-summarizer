# Note Summarizer - Product Backlog

## Epic: NS-EPIC-001 - Audio Transcription Service MVP

### Epic Description

Build a containerized FastAPI application that provides audio-to-text transcription using OpenAI's Whisper API, following Clean Architecture principles, ready for deployment on AWS infrastructure (EC2 + Auto Scaling + ALB + RDS).

### Epic Goals

- Deliver a working transcription API
- Implement Clean Architecture for maintainability
- Containerize application for consistent deployment
- Deploy to AWS infrastructure
- Document architecture and processes

### Success Metrics

- All API endpoints functional and documented
- Docker container runs successfully
- Application deployed to AWS
- Code coverage > 80%
- Zero critical bugs

---

## Sprint Overview

| Sprint | Focus | Duration |
|--------|-------|----------|
| SP1 | Project Setup & Domain Layer | 1 week |
| SP2 | Core Implementation & Testing | 1 week |
| SP3 | Docker, AWS Deployment & Documentation | 1 week |

---

## Sprint 1: Project Setup & Domain Layer

**Sprint Goal**: Establish project foundation with proper structure, configuration, and domain layer implementation.

### NS-001: Project Initialization

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Initialize the Python project with proper structure following Clean Architecture principles.

**Acceptance Criteria**:
- [ ] Project directory structure created as per PRD section 6.3
- [ ] `pyproject.toml` configured with project metadata
- [ ] `requirements.txt` with production dependencies
- [ ] `requirements-dev.txt` with development dependencies
- [ ] `.gitignore` configured for Python projects
- [ ] `.env.example` with all environment variables
- [ ] README.md with basic project information

**Technical Notes**:
```
Dependencies to include:
- fastapi>=0.104.0
- uvicorn[standard]>=0.24.0
- pydantic>=2.0.0
- pydantic-settings>=2.0.0
- python-multipart>=0.0.6
- httpx>=0.25.0
- openai>=1.0.0

Dev dependencies:
- pytest>=7.4.0
- pytest-cov>=4.1.0
- pytest-asyncio>=0.21.0
- ruff>=0.1.0
- mypy>=1.7.0
```

**Definition of Done**:
- All files created and committed
- Virtual environment can be created
- Dependencies install without errors

---

### NS-002: Configuration Management

**Type**: Task
**Priority**: Critical
**Story Points**: 2

**Description**:
Implement configuration management using Pydantic Settings for type-safe environment variable handling.

**Acceptance Criteria**:
- [ ] `src/config.py` created with Settings class
- [ ] All environment variables from PRD section 6.5 supported
- [ ] Default values provided where appropriate
- [ ] Configuration validation on startup
- [ ] Unit tests for configuration loading

**Technical Notes**:
```python
# src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # See PRD section 6.5 for full specification
    openai_api_key: str
    openai_model: str = "whisper-1"
    max_audio_size_mb: int = 25
    # ... etc
```

**Definition of Done**:
- Configuration class implemented
- Tests pass with mock environment
- Invalid configuration raises clear errors

---

### NS-003: Domain Entity - Transcription

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Create the Transcription domain entity that represents the core business object.

**Acceptance Criteria**:
- [ ] `src/domain/entities/transcription.py` created
- [ ] Transcription entity with all required fields (id, text, language, duration, status, etc.)
- [ ] Factory method for creating new transcriptions
- [ ] Immutable design (dataclass with frozen=True or Pydantic model)
- [ ] Unit tests for entity creation and validation

**Technical Notes**:
```python
@dataclass(frozen=True)
class Transcription:
    id: UUID
    text: str
    language: str
    duration_seconds: float
    status: TranscriptionStatus
    file_name: str
    file_size_bytes: int
    created_at: datetime
```

**Definition of Done**:
- Entity implemented with all fields
- Tests cover creation and edge cases
- No external dependencies in domain layer

---

### NS-004: Domain Interface - TranscriptionProvider

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Define the interface (protocol) for transcription providers to enable swapping implementations.

**Acceptance Criteria**:
- [ ] `src/domain/interfaces/transcription_provider.py` created
- [ ] Protocol defined with `transcribe` method
- [ ] TranscriptionResult dataclass for return type
- [ ] Clear docstrings explaining the contract
- [ ] No implementation details in interface

**Technical Notes**:
```python
from typing import Protocol

class TranscriptionProvider(Protocol):
    def transcribe(
        self,
        audio_content: bytes,
        language: str | None = None
    ) -> TranscriptionResult:
        """Transcribe audio content to text."""
        ...
```

**Definition of Done**:
- Interface defined with Protocol
- Return types clearly specified
- Documentation complete

---

### NS-005: Domain Interface - TranscriptionRepository

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Define the repository interface for transcription persistence.

**Acceptance Criteria**:
- [ ] `src/domain/interfaces/transcription_repository.py` created
- [ ] Abstract base class with save, find_by_id methods
- [ ] Async methods for I/O operations
- [ ] Clear docstrings explaining each method
- [ ] Type hints for all parameters and returns

**Technical Notes**:
```python
from abc import ABC, abstractmethod

class TranscriptionRepository(ABC):
    @abstractmethod
    async def save(self, transcription: Transcription) -> str:
        """Save transcription and return ID."""
        pass

    @abstractmethod
    async def find_by_id(self, transcription_id: str) -> Transcription | None:
        """Find transcription by ID or return None."""
        pass
```

**Definition of Done**:
- Interface defined with ABC
- All methods documented
- Type hints complete

---

### NS-006: Application Exceptions

**Type**: Task
**Priority**: Medium
**Story Points**: 1

**Description**:
Create custom exception classes for application-level errors.

**Acceptance Criteria**:
- [ ] `src/application/exceptions.py` created
- [ ] AudioFormatError exception
- [ ] AudioSizeError exception
- [ ] TranscriptionError exception
- [ ] TranscriptionNotFoundError exception
- [ ] All exceptions inherit from base ApplicationError

**Technical Notes**:
```python
class ApplicationError(Exception):
    """Base exception for application errors."""

class AudioFormatError(ApplicationError):
    """Raised when audio format is not supported."""

class AudioSizeError(ApplicationError):
    """Raised when audio file exceeds size limit."""
```

**Definition of Done**:
- All exceptions created
- Proper inheritance hierarchy
- Clear error messages

---

## Sprint 2: Core Implementation & Testing

**Sprint Goal**: Implement use cases, infrastructure components, and API endpoints with comprehensive testing.

### NS-007: OpenAI Transcription Provider

**Type**: Task
**Priority**: Critical
**Story Points**: 5

**Description**:
Implement the OpenAI Whisper provider that satisfies the TranscriptionProvider interface.

**Acceptance Criteria**:
- [ ] `src/infrastructure/llm/openai_provider.py` created
- [ ] Implements TranscriptionProvider protocol
- [ ] Uses OpenAI SDK for Whisper API calls
- [ ] Handles API errors gracefully
- [ ] Supports language parameter
- [ ] Unit tests with mocked OpenAI client
- [ ] Integration test with real API (optional, skippable)

**Technical Notes**:
```python
class OpenAITranscriptionProvider:
    def __init__(self, api_key: str, model: str = "whisper-1"):
        self._client = OpenAI(api_key=api_key)
        self._model = model

    def transcribe(self, audio_content: bytes, language: str | None = None) -> TranscriptionResult:
        # Implementation
```

**Definition of Done**:
- Provider implements interface correctly
- Error handling tested
- Mocked tests pass

---

### NS-008: In-Memory Repository

**Type**: Task
**Priority**: High
**Story Points**: 3

**Description**:
Implement an in-memory repository for transcription storage (MVP, will be replaced with PostgreSQL later).

**Acceptance Criteria**:
- [ ] `src/infrastructure/repositories/in_memory_repository.py` created
- [ ] Implements TranscriptionRepository interface
- [ ] Thread-safe implementation
- [ ] Async methods properly implemented
- [ ] Unit tests for all operations

**Technical Notes**:
```python
class InMemoryTranscriptionRepository(TranscriptionRepository):
    def __init__(self):
        self._storage: dict[str, Transcription] = {}

    async def save(self, transcription: Transcription) -> str:
        self._storage[str(transcription.id)] = transcription
        return str(transcription.id)
```

**Definition of Done**:
- Repository implements interface
- All tests pass
- Thread-safety verified

---

### NS-009: Create Transcription Use Case

**Type**: Task
**Priority**: Critical
**Story Points**: 5

**Description**:
Implement the use case for creating new transcriptions from audio files.

**Acceptance Criteria**:
- [ ] `src/application/use_cases/create_transcription.py` created
- [ ] Validates audio format before processing
- [ ] Validates file size before processing
- [ ] Calls transcription provider
- [ ] Saves result to repository
- [ ] Returns created transcription
- [ ] Unit tests with mocked dependencies

**Technical Notes**:
```python
class CreateTranscriptionUseCase:
    def __init__(
        self,
        provider: TranscriptionProvider,
        repository: TranscriptionRepository,
        settings: Settings
    ):
        self._provider = provider
        self._repository = repository
        self._settings = settings

    async def execute(self, request: CreateTranscriptionRequest) -> Transcription:
        # 1. Validate format
        # 2. Validate size
        # 3. Call provider
        # 4. Create entity
        # 5. Save to repository
        # 6. Return transcription
```

**Definition of Done**:
- Use case implemented
- All validation working
- Tests cover happy path and errors

---

### NS-010: Get Transcription Use Case

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Implement the use case for retrieving transcriptions by ID.

**Acceptance Criteria**:
- [ ] `src/application/use_cases/get_transcription.py` created
- [ ] Validates UUID format
- [ ] Returns transcription if found
- [ ] Raises TranscriptionNotFoundError if not found
- [ ] Unit tests for found and not found scenarios

**Technical Notes**:
```python
class GetTranscriptionUseCase:
    def __init__(self, repository: TranscriptionRepository):
        self._repository = repository

    async def execute(self, transcription_id: str) -> Transcription:
        transcription = await self._repository.find_by_id(transcription_id)
        if transcription is None:
            raise TranscriptionNotFoundError(transcription_id)
        return transcription
```

**Definition of Done**:
- Use case implemented
- Error handling correct
- Tests pass

---

### NS-011: Pydantic Schemas

**Type**: Task
**Priority**: High
**Story Points**: 3

**Description**:
Create Pydantic schemas for API request/response validation.

**Acceptance Criteria**:
- [ ] `src/presentation/schemas/transcription.py` created
- [ ] `src/presentation/schemas/health.py` created
- [ ] TranscriptionResponse schema
- [ ] TranscriptionCreateRequest schema (if needed)
- [ ] HealthResponse schema
- [ ] ErrorResponse schema
- [ ] All schemas documented with examples

**Technical Notes**:
```python
class TranscriptionResponse(BaseModel):
    id: str
    status: str
    text: str
    language: str
    duration_seconds: float
    file_name: str
    file_size_bytes: int
    created_at: datetime

    model_config = ConfigDict(
        json_schema_extra={"example": {...}}
    )
```

**Definition of Done**:
- All schemas created
- OpenAPI examples included
- Validation working

---

### NS-012: Health Check Endpoint

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Implement the health check endpoint for monitoring.

**Acceptance Criteria**:
- [ ] `src/presentation/api/routes/health.py` created
- [ ] GET /api/v1/health endpoint
- [ ] Returns service status, version, environment
- [ ] Returns timestamp
- [ ] Integration test for endpoint

**Technical Notes**:
```python
@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        environment=settings.environment,
        timestamp=datetime.utcnow()
    )
```

**Definition of Done**:
- Endpoint working
- Response matches PRD spec
- Test passes

---

### NS-013: Transcription Endpoints

**Type**: Task
**Priority**: Critical
**Story Points**: 5

**Description**:
Implement the transcription API endpoints.

**Acceptance Criteria**:
- [ ] `src/presentation/api/routes/transcriptions.py` created
- [ ] POST /api/v1/transcriptions endpoint
- [ ] GET /api/v1/transcriptions/{id} endpoint
- [ ] File upload handling with python-multipart
- [ ] Proper error responses
- [ ] Integration tests for both endpoints

**Technical Notes**:
```python
@router.post("/transcriptions", response_model=TranscriptionResponse, status_code=201)
async def create_transcription(
    audio_file: UploadFile,
    language: str | None = Form(None),
    use_case: CreateTranscriptionUseCase = Depends(get_create_use_case)
) -> TranscriptionResponse:
    # Implementation
```

**Definition of Done**:
- Both endpoints working
- File upload tested
- Error handling complete

---

### NS-014: Dependency Injection Setup

**Type**: Task
**Priority**: High
**Story Points**: 3

**Description**:
Configure FastAPI dependency injection for use cases and services.

**Acceptance Criteria**:
- [ ] `src/presentation/api/dependencies.py` created
- [ ] Settings provider function
- [ ] TranscriptionProvider provider function
- [ ] TranscriptionRepository provider function
- [ ] Use case provider functions
- [ ] Proper caching with lru_cache where appropriate

**Technical Notes**:
```python
@lru_cache
def get_settings() -> Settings:
    return Settings()

@lru_cache
def get_transcription_provider() -> TranscriptionProvider:
    settings = get_settings()
    return OpenAITranscriptionProvider(
        api_key=settings.openai_api_key,
        model=settings.openai_model
    )
```

**Definition of Done**:
- All dependencies injectable
- Proper lifecycle management
- Tests can override dependencies

---

### NS-015: FastAPI Application Setup

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Configure the main FastAPI application with all routes and middleware.

**Acceptance Criteria**:
- [ ] `src/main.py` created
- [ ] FastAPI app configured with metadata
- [ ] All routers included
- [ ] Exception handlers registered
- [ ] CORS configured (if needed)
- [ ] OpenAPI documentation working at /docs

**Technical Notes**:
```python
app = FastAPI(
    title="Note Summarizer API",
    description="Audio transcription service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(health_router, prefix="/api/v1", tags=["Health"])
app.include_router(transcriptions_router, prefix="/api/v1", tags=["Transcriptions"])
```

**Definition of Done**:
- Application starts without errors
- All endpoints accessible
- OpenAPI docs generated

---

### NS-016: Unit Test Suite

**Type**: Task
**Priority**: High
**Story Points**: 5

**Description**:
Create comprehensive unit tests for all components.

**Acceptance Criteria**:
- [ ] `tests/conftest.py` with shared fixtures
- [ ] Domain entity tests
- [ ] Use case tests with mocked dependencies
- [ ] Provider tests with mocked OpenAI client
- [ ] Repository tests
- [ ] Code coverage > 80%

**Definition of Done**:
- All tests pass
- Coverage report generated
- No critical paths untested

---

### NS-017: Integration Test Suite

**Type**: Task
**Priority**: Medium
**Story Points**: 3

**Description**:
Create integration tests for API endpoints.

**Acceptance Criteria**:
- [ ] `tests/integration/api/` test directory
- [ ] Health endpoint test
- [ ] Transcription creation test (with mocked LLM)
- [ ] Transcription retrieval test
- [ ] Error response tests

**Definition of Done**:
- All integration tests pass
- Tests use TestClient
- Mocking properly configured

---

## Sprint 3: Docker, AWS Deployment & Documentation

**Sprint Goal**: Containerize application, deploy to AWS, and complete documentation.

### NS-018: Dockerfile Creation

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Create a production-ready Dockerfile with multi-stage build.

**Acceptance Criteria**:
- [ ] Dockerfile created with multi-stage build
- [ ] Builder stage for dependencies
- [ ] Runtime stage with minimal image
- [ ] Non-root user configuration
- [ ] Health check configured
- [ ] `.dockerignore` created
- [ ] Image builds successfully
- [ ] Container runs and responds to health checks

**Technical Notes**:
See ADR-004 for Dockerfile specification.

**Definition of Done**:
- Docker image builds
- Container runs successfully
- Health check passes

---

### NS-019: Docker Compose Setup

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Create Docker Compose configuration for local development.

**Acceptance Criteria**:
- [ ] `docker-compose.yml` created
- [ ] App service configured
- [ ] Environment variables from .env
- [ ] Port mapping configured
- [ ] Health check configured
- [ ] Volume mount for development

**Definition of Done**:
- `docker-compose up` works
- Hot reload functions (development)
- API accessible at localhost:8000

---

### NS-020: AWS VPC Setup

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Create the VPC infrastructure on AWS.

**Acceptance Criteria**:
- [ ] VPC created (10.0.0.0/16) in us-east-1
- [ ] Public subnets in 2 AZs (10.0.1.0/24, 10.0.2.0/24)
- [ ] Private subnets in 2 AZs (10.0.10.0/24, 10.0.20.0/24)
- [ ] Internet Gateway attached
- [ ] Route tables configured
- [ ] Security groups created (ALB, App, DB)

**Definition of Done**:
- VPC resources created
- Subnets properly routed
- Security groups configured

---

### NS-021: EC2 and Auto Scaling Setup

**Type**: Task
**Priority**: Critical
**Story Points**: 5

**Description**:
Configure EC2 instances with Auto Scaling Group.

**Acceptance Criteria**:
- [ ] Launch Template created with Amazon Linux 2
- [ ] User data script to install Docker and run container
- [ ] Auto Scaling Group configured (min: 1, desired: 2, max: 4)
- [ ] Scaling policy based on CPU (70% threshold)
- [ ] Instances in private subnets
- [ ] IAM role for EC2 instances

**Definition of Done**:
- Instances launch successfully
- Docker container runs on startup
- Auto Scaling triggers work

---

### NS-022: Application Load Balancer Setup

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Configure the Application Load Balancer.

**Acceptance Criteria**:
- [ ] ALB created in public subnets
- [ ] Target Group configured for port 8000
- [ ] Health check configured for /api/v1/health
- [ ] HTTP listener on port 80
- [ ] ALB Security Group allows port 80

**Definition of Done**:
- ALB accessible from internet
- Traffic routes to EC2 instances
- Health checks passing

---

### NS-023: RDS PostgreSQL Setup

**Type**: Task
**Priority**: High
**Story Points**: 3

**Description**:
Create RDS PostgreSQL instance for future use.

**Acceptance Criteria**:
- [ ] RDS instance created (db.t3.micro)
- [ ] PostgreSQL engine
- [ ] In private subnet
- [ ] Security group allows port 5432 from App SG
- [ ] Backup configured
- [ ] Connection string documented

**Note**: This is for future use. The application currently uses in-memory storage.

**Definition of Done**:
- RDS instance running
- Accessible from EC2 instances
- Credentials stored securely

---

### NS-024: Deployment Verification

**Type**: Task
**Priority**: Critical
**Story Points**: 3

**Description**:
Verify the complete deployment works end-to-end.

**Acceptance Criteria**:
- [ ] Application accessible via ALB DNS
- [ ] Health endpoint returns 200
- [ ] Transcription creation works
- [ ] Transcription retrieval works
- [ ] Auto Scaling tested
- [ ] No errors in logs

**Definition of Done**:
- All endpoints functional
- Smoke tests pass
- Documentation updated with ALB URL

---

### NS-025: Final Documentation

**Type**: Task
**Priority**: High
**Story Points**: 2

**Description**:
Complete all project documentation.

**Acceptance Criteria**:
- [ ] README.md updated with full instructions
- [ ] CLAUDE.md updated if needed
- [ ] Architecture diagram finalized
- [ ] Deployment runbook created
- [ ] API documentation complete in OpenAPI

**Definition of Done**:
- All documentation complete
- Instructions tested by another person
- No outdated information

---

### NS-026: Project Retrospective Documentation

**Type**: Task
**Priority**: Medium
**Story Points**: 1

**Description**:
Document lessons learned and migration process.

**Acceptance Criteria**:
- [ ] Lessons learned documented
- [ ] Challenges and solutions noted
- [ ] Recommendations for future improvements
- [ ] Migration process summary

**Definition of Done**:
- Retrospective document created
- Key learnings captured

---

## Backlog Summary

| Sprint | Tickets | Total Story Points |
|--------|---------|-------------------|
| SP1 | NS-001 to NS-006 | 12 |
| SP2 | NS-007 to NS-017 | 39 |
| SP3 | NS-018 to NS-026 | 25 |
| **Total** | **26 tickets** | **76 points** |

---

## Definition of Ready (DoR)

A ticket is ready for development when:
- [ ] Acceptance criteria are clear and testable
- [ ] Technical notes provide implementation guidance
- [ ] Dependencies are identified and available
- [ ] No blockers exist

## Definition of Done (DoD)

A ticket is done when:
- [ ] All acceptance criteria are met
- [ ] Code follows project standards (CLAUDE.md)
- [ ] Unit tests written and passing
- [ ] Code reviewed (if applicable)
- [ ] Documentation updated
- [ ] No regressions introduced
