# CLAUDE.md - AI Development Guide for Note Summarizer

## Project Overview

Note Summarizer is a FastAPI-based audio transcription service that uses OpenAI's Whisper API to convert audio files into text. The application follows Clean Architecture principles and is designed for deployment on AWS (EC2 + Auto Scaling + ALB + RDS).

## Quick Start Commands

```bash
# Install Poetry (if not installed)
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Run locally (development)
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
poetry run pytest tests/ -v

# Run tests with coverage
poetry run pytest tests/ --cov=src --cov-report=html

# Build Docker image
docker build -t note-summarizer:latest .

# Run Docker container
docker run -p 8000:8000 --env-file .env note-summarizer:latest

# Run with Docker Compose
docker-compose up -d

# Lint code
poetry run ruff check src/
poetry run ruff format src/

# Type checking
poetry run mypy src/

# Add a new dependency
poetry add <package-name>

# Add a dev dependency
poetry add --group dev <package-name>

# Update dependencies
poetry update
```

## Project Structure

```
note-summarizer/
├── src/
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Pydantic settings configuration
│   ├── domain/                    # Business entities and interfaces
│   │   ├── entities/
│   │   │   └── transcription.py   # Transcription entity
│   │   └── interfaces/
│   │       ├── transcription_provider.py   # LLM provider interface
│   │       └── transcription_repository.py # Repository interface
│   ├── application/               # Use cases
│   │   ├── use_cases/
│   │   │   ├── create_transcription.py
│   │   │   └── get_transcription.py
│   │   └── exceptions.py
│   ├── infrastructure/            # External implementations
│   │   ├── llm/
│   │   │   └── openai_provider.py
│   │   └── repositories/
│   │       └── in_memory_repository.py
│   └── presentation/              # API layer
│       ├── api/
│       │   ├── routes/
│       │   │   ├── health.py
│       │   │   └── transcriptions.py
│       │   └── dependencies.py
│       └── schemas/
│           ├── transcription.py
│           └── health.py
├── tests/
│   ├── unit/
│   └── integration/
├── docs/
│   ├── PRD.md
│   ├── BACKLOG.md
│   ├── adr/
│   └── infrastructure/
├── terraform/                     # AWS infrastructure as code
├── pyproject.toml                 # Poetry configuration
├── poetry.lock                    # Locked dependencies
└── Dockerfile
```

## Architecture Guidelines

### Clean Architecture Layers

1. **Domain Layer** (`src/domain/`)
   - Contains business entities and interfaces
   - NO external dependencies (no FastAPI, no OpenAI SDK)
   - Pure Python with dataclasses or Pydantic models
   - Interfaces defined using `Protocol` or `ABC`

2. **Application Layer** (`src/application/`)
   - Contains use cases that orchestrate business logic
   - Depends only on domain layer interfaces
   - Each use case is a single class with an `execute` method

3. **Infrastructure Layer** (`src/infrastructure/`)
   - Implements domain interfaces
   - Contains external service integrations (OpenAI, database)
   - Can depend on domain layer only

4. **Presentation Layer** (`src/presentation/`)
   - FastAPI routes and Pydantic schemas
   - Handles HTTP concerns (request/response)
   - Uses dependency injection for use cases

### Dependency Flow

```
Presentation → Application → Domain ← Infrastructure
```

## Code Standards

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Variables | snake_case | `transcription_result` |
| Functions | snake_case, verb-based | `create_transcription` |
| Classes | PascalCase | `TranscriptionProvider` |
| Constants | UPPER_SNAKE_CASE | `MAX_AUDIO_SIZE_MB` |
| Files | snake_case | `transcription_repository.py` |

### Function Rules

- Maximum 3 arguments per function
- Use configuration objects for more parameters
- Single responsibility principle
- All functions must have type hints
- All public functions must have docstrings

### Docstring Format

```python
def function_name(arg1: str, arg2: int) -> ReturnType:
    """
    Brief description of what the function does.

    Detailed explanation of the implementation if needed.

    Args:
        arg1: Description of arg1.
        arg2: Description of arg2.

    Returns:
        Description of the return value.

    Raises:
        ExceptionType: When this exception is raised.
    """
```

### Import Order

1. Standard library imports
2. Third-party imports
3. Local application imports

```python
# Standard library
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

# Third-party
from fastapi import APIRouter, Depends
from pydantic import BaseModel

# Local
from src.domain.entities.transcription import Transcription
from src.application.use_cases.create_transcription import CreateTranscriptionUseCase
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/transcriptions` | Create transcription |
| GET | `/api/v1/transcriptions/{id}` | Get transcription |

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key |
| `OPENAI_MODEL` | No | `whisper-1` | Whisper model |
| `MAX_AUDIO_SIZE_MB` | No | `25` | Max file size |
| `SUPPORTED_FORMATS` | No | `mp3,wav,m4a,ogg` | Allowed formats |
| `LOG_LEVEL` | No | `INFO` | Log level |
| `ENVIRONMENT` | No | `development` | Environment name |

## Testing Guidelines

### Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── unit/
│   ├── domain/              # Entity tests
│   ├── application/         # Use case tests (mock interfaces)
│   └── infrastructure/      # Provider tests
└── integration/
    └── api/                 # Full API tests
```

### Running Tests

```bash
# All tests
poetry run pytest tests/ -v

# Unit tests only
poetry run pytest tests/unit/ -v

# Integration tests only
poetry run pytest tests/integration/ -v

# With coverage
poetry run pytest tests/ --cov=src --cov-report=term-missing
```

### Test Naming

```python
def test_create_transcription_success():
    """Test successful transcription creation."""

def test_create_transcription_invalid_format_raises_error():
    """Test that invalid format raises AudioFormatError."""
```

## Common Tasks

### Adding a New Endpoint

1. Create Pydantic schema in `src/presentation/schemas/`
2. Create use case in `src/application/use_cases/`
3. Add route in `src/presentation/api/routes/`
4. Register route in `src/main.py`
5. Add tests

### Adding a New Provider

1. Create interface in `src/domain/interfaces/`
2. Implement provider in `src/infrastructure/`
3. Register in `src/presentation/api/dependencies.py`

### Modifying Configuration

1. Add variable to `src/config.py` Settings class
2. Update `.env.example`
3. Update this CLAUDE.md file

### Adding Dependencies

```bash
# Add a production dependency
poetry add <package-name>

# Add a dev dependency
poetry add --group dev <package-name>

# Remove a dependency
poetry remove <package-name>
```

## Error Handling

### Application Exceptions

```python
# src/application/exceptions.py
class AudioFormatError(Exception):
    """Raised when audio format is not supported."""

class AudioSizeError(Exception):
    """Raised when audio file exceeds size limit."""

class TranscriptionError(Exception):
    """Raised when transcription fails."""
```

### HTTP Error Responses

All errors return consistent JSON format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": {}
  }
}
```

## Documentation

- **PRD**: `docs/PRD.md` - Full product requirements
- **Backlog**: `docs/BACKLOG.md` - Sprint backlog and tickets
- **ADRs**: `docs/adr/` - Architecture decisions
- **Infrastructure**: `docs/infrastructure/` - AWS deployment docs
- **API Docs**: `http://localhost:8000/docs` - Swagger UI
- **ReDoc**: `http://localhost:8000/redoc` - Alternative API docs

## AWS Deployment

Target architecture:
- **Region**: us-east-1
- **Compute**: EC2 t3.small with Auto Scaling
- **Load Balancer**: Application Load Balancer
- **Database**: RDS PostgreSQL db.t3.micro

Deploy with Terraform:
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

See `docs/infrastructure/` for deployment guide and architecture diagrams.

## Key Decisions (ADRs)

| ADR | Decision |
|-----|----------|
| ADR-001 | AWS as cloud provider (us-east-1) |
| ADR-002 | FastAPI as web framework |
| ADR-003 | Clean Architecture pattern |
| ADR-004 | Docker with multi-stage builds |
| ADR-005 | OpenAI Whisper API for transcription |

## Troubleshooting

### Common Issues

1. **OpenAI API errors**: Check `OPENAI_API_KEY` is set correctly
2. **File upload fails**: Verify file size < 25MB and format is supported
3. **Docker build fails**: Ensure Docker daemon is running
4. **Tests fail**: Run `poetry install` to ensure all dependencies are installed
5. **Poetry not found**: Install with `curl -sSL https://install.python-poetry.org | python3 -`

### Debug Mode

```bash
# Run with debug logging
LOG_LEVEL=DEBUG poetry run uvicorn src.main:app --reload
```

## Reference

For questions about the codebase, refer to:
- Product requirements: `docs/PRD.md`
- Sprint backlog: `docs/BACKLOG.md`
- Architecture decisions: `docs/adr/`
- Infrastructure deployment: `docs/infrastructure/`
- Terraform configuration: `terraform/`
