# Product Requirements Document (PRD)

# Note Summarizer - Speech AI

**Version:** 1.0
**Date:** December 2024
**Author:** Speech AI Engineering Team
**Status:** Draft

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Goals and Objectives](#3-goals-and-objectives)
4. [Scope](#4-scope)
5. [User Stories](#5-user-stories)
6. [Technical Requirements](#6-technical-requirements)
7. [API Specification](#7-api-specification)
8. [AWS Architecture](#8-aws-architecture)
9. [Non-Functional Requirements](#9-non-functional-requirements)
10. [Success Criteria](#10-success-criteria)
11. [Implementation Guide](#11-implementation-guide)
12. [Future Considerations](#12-future-considerations)
13. [Appendices](#13-appendices)

---

## 1. Executive Summary

Note Summarizer is a SaaS application developed by Speech AI that transforms meeting transcripts into actionable reports. This document outlines the technical requirements for building the core functionality: receiving an audio file and generating a transcription using an LLM.

This project serves as the foundation for AWS migration, enabling the company to scale from on-premises infrastructure to cloud-based deployment, supporting a projected **60% customer growth over 12 months**.

### Key Deliverables

| Deliverable | Description |
|-------------|-------------|
| FastAPI Application | Containerized Python application with clean architecture |
| Audio Transcription | LLM-powered audio-to-text conversion |
| Docker Configuration | Production-ready Dockerfile for AWS deployment |
| API Documentation | OpenAPI/Swagger specification |
| AWS Architecture | Migration-ready cloud infrastructure design |

---

## 2. Problem Statement

### Current State

Speech AI currently operates Note Summarizer on **on-premises infrastructure**, which presents several challenges:

- **Scalability Limitations**: Physical hardware cannot dynamically scale to meet demand
- **Operational Overhead**: Team must manage servers, security patches, and hardware maintenance
- **Availability Risks**: Single point of failure with limited redundancy options
- **Compliance Burden**: Managing LGPD compliance on-premises requires significant effort

### Desired State

Migrate to AWS cloud infrastructure to achieve:

- **Elastic Scalability**: Auto-scaling to handle 60%+ growth
- **Reduced Operations**: Managed services reduce maintenance burden
- **High Availability**: Multi-AZ deployment with automatic failover
- **Simplified Compliance**: Leverage AWS compliance certifications

### Constraints

| Constraint | Description |
|------------|-------------|
| Parallel Operation | On-premises must run during migration |
| LGPD Compliance | All data handling must comply with Brazilian data protection law |
| Budget Control | Monthly AWS spending limits must be enforced |
| Team Availability | Partial team allocation during migration |

---

## 3. Goals and Objectives

### Business Goals

| Goal | Metric | Target |
|------|--------|--------|
| Customer Growth | Active users | +60% in 12 months |
| Availability | Uptime | 99.9% SLA |
| Operational Efficiency | Infrastructure management time | -50% |

### Technical Goals

| Goal | Description |
|------|-------------|
| Containerization | Create production-ready Docker image |
| Clean Architecture | Implement maintainable, testable code structure |
| API Design | RESTful API with OpenAPI documentation |
| Cloud Readiness | Application ready for AWS deployment |

---

## 4. Scope

### In Scope

- Audio file upload endpoint (POST)
- LLM-based transcription generation
- Transcription retrieval endpoint (GET)
- Health check endpoint
- Dockerized application
- Clean architecture implementation
- OpenAPI documentation
- In-memory data storage

### Out of Scope

| Feature | Rationale |
|---------|-----------|
| Meeting Summarization | Future phase - requires additional LLM integration |
| Action Items Extraction | Future phase - NLP processing |
| User Authentication | Future phase - AWS Cognito integration |
| Persistent Database | Future phase - RDS PostgreSQL |
| Workspace Management | Future phase - multi-tenancy |
| Team Sharing | Future phase - collaboration features |

---

## 5. User Stories

### US-001: Upload Audio for Transcription

**As a** user
**I want to** upload an audio file of my meeting
**So that** I can get a text transcription of the conversation

**Acceptance Criteria:**
- User can upload audio files (mp3, wav, m4a formats)
- Maximum file size is 25MB
- System returns transcription within reasonable time
- Transcription includes metadata (duration, language)

### US-002: Retrieve Transcription

**As a** user
**I want to** retrieve a previously generated transcription
**So that** I can review or share it later

**Acceptance Criteria:**
- User can retrieve transcription by ID
- Response includes full text and metadata
- Returns 404 if transcription not found

### US-003: Check Service Health

**As a** system administrator
**I want to** check the health of the service
**So that** I can monitor system availability

**Acceptance Criteria:**
- Health endpoint returns service status
- Response includes version information
- Returns appropriate status codes

---

## 6. Technical Requirements

### 6.1 Technology Stack

| Component | Technology | Version | Rationale |
|-----------|------------|---------|-----------|
| Language | Python | 3.11+ | Team expertise, AI/ML ecosystem |
| Framework | FastAPI | 0.104+ | Async support, automatic OpenAPI |
| Validation | Pydantic | 2.0+ | Type safety, serialization |
| HTTP Client | httpx | 0.25+ | Async HTTP for LLM calls |
| Containerization | Docker | 24.0+ | Consistent deployment |
| LLM Provider | OpenAI | Whisper API | Industry standard transcription |

### 6.2 Architecture Pattern

The application follows **Clean Architecture** principles (see [ADR-003](adr/ADR-003-architecture-pattern.md)):

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │   Routes    │  │   Schemas   │  │     Dependencies        │  │
│  │  (FastAPI)  │  │  (Pydantic) │  │  (Dependency Injection) │  │
│  └──────┬──────┘  └─────────────┘  └─────────────────────────┘  │
│         │                                                        │
└─────────┼────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                          │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                      Use Cases                          │    │
│  │  • CreateTranscriptionUseCase                           │    │
│  │  • GetTranscriptionUseCase                              │    │
│  └─────────────────────────────────────────────────────────┘    │
│                              │                                   │
└──────────────────────────────┼───────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        DOMAIN LAYER                             │
│  ┌─────────────────┐  ┌─────────────────────────────────────┐   │
│  │    Entities     │  │            Interfaces               │   │
│  │  • Transcription│  │  • TranscriptionProvider (Protocol) │   │
│  │                 │  │  • TranscriptionRepository (ABC)    │   │
│  └─────────────────┘  └─────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                               ▲
                               │
┌─────────────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE LAYER                         │
│  ┌─────────────────────┐  ┌─────────────────────────────────┐   │
│  │    LLM Providers    │  │         Repositories            │   │
│  │  • OpenAIProvider   │  │  • InMemoryRepository           │   │
│  │                     │  │  • (Future: PostgresRepository) │   │
│  └─────────────────────┘  └─────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 6.3 Project Structure

```
note-summarizer/
├── src/
│   ├── __init__.py
│   ├── main.py                          # Application entry point
│   ├── config.py                        # Configuration management
│   │
│   ├── domain/                          # Enterprise business rules
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   └── transcription.py         # Transcription entity
│   │   └── interfaces/
│   │       ├── __init__.py
│   │       ├── transcription_provider.py    # LLM provider interface
│   │       └── transcription_repository.py  # Repository interface
│   │
│   ├── application/                     # Application business rules
│   │   ├── __init__.py
│   │   ├── use_cases/
│   │   │   ├── __init__.py
│   │   │   ├── create_transcription.py  # Create transcription use case
│   │   │   └── get_transcription.py     # Get transcription use case
│   │   └── exceptions.py                # Application exceptions
│   │
│   ├── infrastructure/                  # External interfaces
│   │   ├── __init__.py
│   │   ├── llm/
│   │   │   ├── __init__.py
│   │   │   └── openai_provider.py       # OpenAI Whisper implementation
│   │   └── repositories/
│   │       ├── __init__.py
│   │       └── in_memory_repository.py  # In-memory storage
│   │
│   └── presentation/                    # API layer
│       ├── __init__.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes/
│       │   │   ├── __init__.py
│       │   │   ├── health.py            # Health check routes
│       │   │   └── transcriptions.py    # Transcription routes
│       │   └── dependencies.py          # FastAPI dependencies
│       └── schemas/
│           ├── __init__.py
│           ├── transcription.py         # Request/response schemas
│           └── health.py                # Health check schemas
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                      # Pytest fixtures
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── domain/
│   │   ├── application/
│   │   └── infrastructure/
│   └── integration/
│       ├── __init__.py
│       └── api/
│
├── docs/
│   ├── PRD.md                           # This document
│   └── adr/                             # Architecture Decision Records
│       ├── ADR-001-cloud-provider.md
│       ├── ADR-002-application-framework.md
│       ├── ADR-003-architecture-pattern.md
│       ├── ADR-004-containerization.md
│       └── ADR-005-llm-provider.md
│
├── Dockerfile                           # Production Dockerfile
├── docker-compose.yml                   # Local development setup
├── requirements.txt                     # Production dependencies
├── requirements-dev.txt                 # Development dependencies
├── pyproject.toml                       # Project configuration
├── .env.example                         # Environment template
├── .dockerignore                        # Docker ignore file
├── .gitignore                           # Git ignore file
└── README.md                            # Project README
```

### 6.4 Code Standards

#### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Variables | snake_case, descriptive | `transcription_result` |
| Functions | snake_case, verb-based | `create_transcription` |
| Classes | PascalCase, noun-based | `TranscriptionProvider` |
| Constants | UPPER_SNAKE_CASE | `MAX_AUDIO_SIZE_MB` |
| Files | snake_case | `transcription_repository.py` |

#### Function Design Rules

1. **Maximum 3 arguments** - Use configuration objects for more
2. **Single responsibility** - One function, one purpose
3. **Short functions** - Prefer under 20 lines
4. **No side effects** - Or clearly document them
5. **Type hints required** - All parameters and return types

#### Docstring Format

```python
def transcribe_audio(
    audio_content: bytes,
    language: str,
    format_hint: str
) -> TranscriptionResult:
    """
    Transcribe audio content to text using the configured LLM provider.

    This function processes raw audio bytes through the OpenAI Whisper API
    to generate a text transcription. Large files are automatically chunked
    to comply with API limits.

    Args:
        audio_content: Raw audio bytes. Supported formats: mp3, wav, m4a.
            Maximum size is defined by MAX_AUDIO_SIZE_MB configuration.
        language: ISO 639-1 language code (e.g., 'en' for English,
            'pt' for Portuguese). Used to improve transcription accuracy.
        format_hint: File format hint to help the API process the audio
            correctly. Should match the actual audio format.

    Returns:
        TranscriptionResult: Object containing:
            - text: The transcribed text content
            - duration_seconds: Audio duration in seconds
            - language: Detected or specified language
            - confidence: Transcription confidence score (0-1)

    Raises:
        AudioFormatError: When the audio format is not supported or
            the file is corrupted.
        AudioSizeError: When the audio file exceeds MAX_AUDIO_SIZE_MB.
        TranscriptionError: When the LLM provider fails to process
            the audio after retries.
        RateLimitError: When API rate limits are exceeded.

    Example:
        >>> with open("meeting.mp3", "rb") as f:
        ...     audio_data = f.read()
        >>> result = transcribe_audio(audio_data, "en", "mp3")
        >>> print(result.text[:100])
        'Welcome everyone to today's meeting...'

    Note:
        The function implements exponential backoff for transient failures.
        See TranscriptionProvider interface for retry configuration.
    """
```

### 6.5 Configuration

#### Environment Variables

| Variable | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `OPENAI_API_KEY` | string | Yes | - | OpenAI API authentication key |
| `OPENAI_MODEL` | string | No | `whisper-1` | Whisper model version |
| `MAX_AUDIO_SIZE_MB` | int | No | `25` | Maximum upload file size |
| `SUPPORTED_FORMATS` | string | No | `mp3,wav,m4a,ogg` | Allowed audio formats |
| `DEFAULT_LANGUAGE` | string | No | `en` | Default transcription language |
| `LOG_LEVEL` | string | No | `INFO` | Application log level |
| `API_VERSION` | string | No | `v1` | API version prefix |
| `ENVIRONMENT` | string | No | `development` | Runtime environment |
| `HOST` | string | No | `0.0.0.0` | Server bind address |
| `PORT` | int | No | `8000` | Server port |

#### Configuration Class

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables.

    Uses pydantic-settings for automatic type coercion and validation.
    All sensitive values should be provided via environment variables,
    never committed to source control.
    """

    # API Configuration
    api_version: str = "v1"
    environment: str = "development"
    host: str = "0.0.0.0"
    port: int = 8000

    # OpenAI Configuration
    openai_api_key: str
    openai_model: str = "whisper-1"

    # Audio Processing
    max_audio_size_mb: int = 25
    supported_formats: str = "mp3,wav,m4a,ogg"
    default_language: str = "en"

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
```

---

## 7. API Specification

### 7.1 Base URL

```
Development: http://localhost:8000/api/v1
Production:  https://api.speechai.com/api/v1
```

### 7.2 Endpoints Overview

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/health` | Service health check | No |
| `POST` | `/transcriptions` | Create new transcription | No* |
| `GET` | `/transcriptions/{id}` | Get transcription by ID | No* |

*Authentication will be added in future phases

### 7.3 Endpoint Details

#### GET /health

Check service health and readiness.

**Response 200 OK:**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production",
  "timestamp": "2024-12-14T10:30:00Z",
  "checks": {
    "api": "ok",
    "llm_provider": "ok"
  }
}
```

**Response Schema:**

| Field | Type | Description |
|-------|------|-------------|
| status | string | Service status: `healthy` or `unhealthy` |
| version | string | Application version |
| environment | string | Runtime environment |
| timestamp | string | ISO 8601 timestamp |
| checks | object | Individual component health checks |

---

#### POST /transcriptions

Upload an audio file and create a transcription.

**Request:**

- Content-Type: `multipart/form-data`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| audio_file | file | Yes | Audio file (mp3, wav, m4a, ogg) |
| language | string | No | ISO 639-1 language code |

**Example Request:**

```bash
curl -X POST "http://localhost:8000/api/v1/transcriptions" \
  -H "Content-Type: multipart/form-data" \
  -F "audio_file=@meeting.mp3" \
  -F "language=en"
```

**Response 201 Created:**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "text": "Welcome everyone to today's meeting. Let's start by reviewing the agenda...",
  "language": "en",
  "duration_seconds": 1847.5,
  "file_name": "meeting.mp3",
  "file_size_bytes": 15728640,
  "created_at": "2024-12-14T10:30:00Z"
}
```

**Response Schema:**

| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Unique transcription identifier |
| status | string | Processing status: `completed`, `failed` |
| text | string | Transcribed text content |
| language | string | Language code used/detected |
| duration_seconds | float | Audio duration in seconds |
| file_name | string | Original file name |
| file_size_bytes | int | File size in bytes |
| created_at | string | ISO 8601 creation timestamp |

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 400 | `INVALID_FORMAT` | Unsupported audio format |
| 400 | `FILE_TOO_LARGE` | File exceeds size limit |
| 422 | `VALIDATION_ERROR` | Request validation failed |
| 500 | `TRANSCRIPTION_FAILED` | LLM processing error |

---

#### GET /transcriptions/{id}

Retrieve a transcription by its ID.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| id | string (UUID) | Transcription identifier |

**Example Request:**

```bash
curl "http://localhost:8000/api/v1/transcriptions/550e8400-e29b-41d4-a716-446655440000"
```

**Response 200 OK:**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "text": "Welcome everyone to today's meeting...",
  "language": "en",
  "duration_seconds": 1847.5,
  "file_name": "meeting.mp3",
  "file_size_bytes": 15728640,
  "created_at": "2024-12-14T10:30:00Z"
}
```

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 404 | `NOT_FOUND` | Transcription not found |
| 422 | `INVALID_ID` | Invalid UUID format |

### 7.4 Error Response Format

All error responses follow a consistent format:

```json
{
  "error": {
    "code": "INVALID_FORMAT",
    "message": "The uploaded file format is not supported",
    "details": {
      "provided_format": "txt",
      "supported_formats": ["mp3", "wav", "m4a", "ogg"]
    }
  },
  "request_id": "req_abc123",
  "timestamp": "2024-12-14T10:30:00Z"
}
```

---

## 8. AWS Architecture

### 8.1 Architecture Overview

The AWS architecture is designed for **simplicity and ease of setup**, using a straightforward pattern with EC2, Auto Scaling, ALB, and RDS. This architecture is deployed in **us-east-1** (N. Virginia) for cost-effectiveness.

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         AWS CLOUD (us-east-1)                            │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │                        VPC (10.0.0.0/16)                           │  │
│  │                                                                     │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │                    PUBLIC SUBNETS                             │  │  │
│  │  │                                                               │  │  │
│  │  │   ┌─────────────────┐           ┌─────────────────┐          │  │  │
│  │  │   │  Public Subnet  │           │  Public Subnet  │          │  │  │
│  │  │   │   10.0.1.0/24   │           │   10.0.2.0/24   │          │  │  │
│  │  │   │    (us-east-1a) │           │   (us-east-1b)  │          │  │  │
│  │  │   └────────┬────────┘           └────────┬────────┘          │  │  │
│  │  │            │                             │                    │  │  │
│  │  └────────────┼─────────────────────────────┼────────────────────┘  │  │
│  │               │                             │                       │  │
│  │               ▼                             ▼                       │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │              APPLICATION LOAD BALANCER (ALB)                 │  │  │
│  │  │                                                              │  │  │
│  │  │   • HTTP (80) → HTTP (8000)                                  │  │  │
│  │  │   • Health checks: /api/v1/health                            │  │  │
│  │  │                                                              │  │  │
│  │  └──────────────────────────┬───────────────────────────────────┘  │  │
│  │                             │                                       │  │
│  │  ┌──────────────────────────┼───────────────────────────────────┐  │  │
│  │  │                    PRIVATE SUBNETS                           │  │  │
│  │  │                          │                                    │  │  │
│  │  │    ┌─────────────────────┴─────────────────────┐             │  │  │
│  │  │    │                                           │             │  │  │
│  │  │    ▼                                           ▼             │  │  │
│  │  │  ┌─────────────────┐           ┌─────────────────┐          │  │  │
│  │  │  │ Private Subnet  │           │ Private Subnet  │          │  │  │
│  │  │  │  10.0.10.0/24   │           │  10.0.20.0/24   │          │  │  │
│  │  │  │  (us-east-1a)   │           │  (us-east-1b)   │          │  │  │
│  │  │  │                 │           │                 │          │  │  │
│  │  │  │  ┌───────────┐  │           │  ┌───────────┐  │          │  │  │
│  │  │  │  │    EC2    │  │           │  │    EC2    │  │          │  │  │
│  │  │  │  │ t3.small  │  │           │  │ t3.small  │  │          │  │  │
│  │  │  │  │ (Docker)  │  │           │  │ (Docker)  │  │          │  │  │
│  │  │  │  └───────────┘  │           │  └───────────┘  │          │  │  │
│  │  │  └─────────────────┘           └─────────────────┘          │  │  │
│  │  │           │                             │                    │  │  │
│  │  │           └──────────────┬──────────────┘                    │  │  │
│  │  │                          │                                   │  │  │
│  │  │  ┌───────────────────────┴────────────────────────┐         │  │  │
│  │  │  │            AUTO SCALING GROUP                  │         │  │  │
│  │  │  │                                                │         │  │  │
│  │  │  │   • Min: 1  |  Desired: 2  |  Max: 4          │         │  │  │
│  │  │  │   • Scale on CPU > 70%                        │         │  │  │
│  │  │  │                                                │         │  │  │
│  │  │  └────────────────────────────────────────────────┘         │  │  │
│  │  │                                                              │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                             │                                       │  │
│  │                             ▼                                       │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │                    DATABASE SUBNET                           │  │  │
│  │  │                                                              │  │  │
│  │  │           ┌──────────────────────────────┐                   │  │  │
│  │  │           │         RDS PostgreSQL       │                   │  │  │
│  │  │           │          db.t3.micro         │                   │  │  │
│  │  │           │       (Single Instance)      │                   │  │  │
│  │  │           └──────────────────────────────┘                   │  │  │
│  │  │                                                              │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                                                     │  │
│  └────────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  ┌────────────────────┐                                                  │
│  │  EXTERNAL SERVICES │                                                  │
│  │                    │                                                  │
│  │   • OpenAI API     │                                                  │
│  │                    │                                                  │
│  └────────────────────┘                                                  │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

                                    │
                                    │ HTTP
                                    ▼
                        ┌───────────────────────┐
                        │       USERS           │
                        │   (Internet Access)   │
                        └───────────────────────┘
```

### 8.2 Architecture Components

#### Network Layer

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| VPC | 10.0.0.0/16 | Isolated network environment |
| Public Subnets | 10.0.1.0/24, 10.0.2.0/24 | Load balancer |
| Private Subnets | 10.0.10.0/24, 10.0.20.0/24 | Application servers |
| Internet Gateway | - | Public internet access |

#### Compute Layer

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| EC2 Instances | t3.small | Docker host for application |
| Auto Scaling Group | Min: 1, Desired: 2, Max: 4 | Automatic scaling |
| Launch Template | Amazon Linux 2, Docker | Consistent instance configuration |

#### Load Balancing

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Application Load Balancer | Internet-facing | Traffic distribution |
| Target Group | Port 8000, HTTP | Health monitoring |
| Listener | HTTP 80 → HTTP 8000 | Request forwarding |

#### Database Layer

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| RDS PostgreSQL | db.t3.micro (Single Instance) | Data persistence |

#### Security

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| ALB Security Group | Inbound: 80 | Public access control |
| App Security Group | Inbound: 8000 from ALB | Application access |
| DB Security Group | Inbound: 5432 from App | Database access |

### 8.3 Architecture Diagram (Mermaid)

```mermaid
flowchart TB
    subgraph Internet
        Users[("Users")]
    end

    subgraph AWS["AWS Cloud (us-east-1)"]
        subgraph VPC["VPC (10.0.0.0/16)"]
            subgraph PublicSubnets["Public Subnets"]
                ALB["Application Load Balancer<br/>HTTP/80"]
            end

            subgraph PrivateSubnets["Private Subnets"]
                subgraph ASG["Auto Scaling Group"]
                    EC2_1["EC2 t3.small<br/>Docker<br/>(us-east-1a)"]
                    EC2_2["EC2 t3.small<br/>Docker<br/>(us-east-1b)"]
                end
            end

            subgraph DBSubnet["Database Subnet"]
                RDS[("RDS PostgreSQL<br/>db.t3.micro")]
            end
        end
    end

    subgraph External["External Services"]
        OpenAI["OpenAI API<br/>Whisper"]
    end

    Users -->|HTTP| ALB
    ALB -->|HTTP:8000| EC2_1
    ALB -->|HTTP:8000| EC2_2
    EC2_1 -->|Port 5432| RDS
    EC2_2 -->|Port 5432| RDS
    EC2_1 -->|HTTPS| OpenAI
    EC2_2 -->|HTTPS| OpenAI

    classDef compute fill:#ED7100,stroke:#232F3E,color:white
    classDef database fill:#3B48CC,stroke:#232F3E,color:white
    classDef network fill:#8C4FFF,stroke:#232F3E,color:white
    classDef external fill:#10B981,stroke:#064E3B,color:white

    class ALB network
    class EC2_1,EC2_2,ASG compute
    class RDS database
    class OpenAI external
```

### 8.4 Security Groups Configuration

#### ALB Security Group

```hcl
# Inbound Rules
- Port 80 (HTTP) from 0.0.0.0/0

# Outbound Rules
- All traffic to VPC CIDR
```

#### Application Security Group

```hcl
# Inbound Rules
- Port 8000 from ALB Security Group

# Outbound Rules
- Port 443 to 0.0.0.0/0  # OpenAI API
- Port 5432 to DB Security Group
```

#### Database Security Group

```hcl
# Inbound Rules
- Port 5432 from Application Security Group

# Outbound Rules
- None (stateful)
```

### 8.5 Cost Estimation (Monthly)

| Service | Configuration | Hourly Rate | Estimated Monthly |
|---------|---------------|-------------|-------------------|
| EC2 (2x t3.small) | On-demand, 730 hrs | $0.0208/hr each | ~$30.36 |
| ALB | Base + ~1 LCU | $0.0252 + $0.008/LCU-hr | ~$24.24 |
| RDS (db.t3.micro) | Single Instance | ~$0.018/hr | ~$13.14 |
| RDS Storage | 20GB gp2 | $0.115/GB-month | ~$2.30 |
| **Total** | | | **~$70-75/month** |

*Note: Cost estimation created using [AWS Pricing Calculator](https://calculator.aws/). Actual costs may vary based on usage, data transfer, and AWS pricing changes.*

### 8.6 Scaling Strategy

| Metric | Threshold | Action |
|--------|-----------|--------|
| CPU Utilization | > 70% for 5 min | Scale out (+1 instance) |
| CPU Utilization | < 30% for 10 min | Scale in (-1 instance) |
| Health Check | 2 failures | Replace instance |

---

## 9. Non-Functional Requirements

### 9.1 Performance

| Metric | Requirement | Measurement |
|--------|-------------|-------------|
| API Response Time | < 500ms (excluding LLM) | P95 latency |
| Transcription Time | < 2x audio duration | Processing time |
| Concurrent Requests | 100+ simultaneous | Load testing |
| Throughput | 1000 requests/minute | Peak capacity |

### 9.2 Availability

| Metric | Requirement | Notes |
|--------|-------------|-------|
| Uptime | 99.9% | ~8.7 hours downtime/year |
| Recovery Time | < 5 minutes | Automatic failover |
| Backup Frequency | Daily | RDS automated backups |
| Retention Period | 7 days | Point-in-time recovery |

### 9.3 Security

| Requirement | Implementation |
|-------------|----------------|
| Data Encryption (Transit) | HTTPS for external APIs |
| Data Encryption (Rest) | RDS encryption |
| Access Control | Security Groups |

### 9.4 Maintainability

| Metric | Requirement |
|--------|-------------|
| Code Coverage | > 80% |
| Documentation | OpenAPI spec, README, ADRs |
| Deployment | Zero-downtime rolling updates |

---

## 10. Success Criteria

### 10.1 Acceptance Criteria

| ID | Criterion | Verification |
|----|-----------|--------------|
| AC-01 | Audio file upload via API | Manual test |
| AC-02 | Transcription generated by LLM | Manual test |
| AC-03 | API documented with OpenAPI | Swagger UI accessible |
| AC-04 | Application runs in Docker | `docker run` successful |
| AC-05 | Clean architecture implemented | Code review |
| AC-06 | Code standards followed | Linting passes |
| AC-07 | Health check operational | Endpoint returns 200 |

### 10.2 Migration Success Criteria

| ID | Criterion | Verification |
|----|-----------|--------------|
| MC-01 | Application deployed to AWS | ALB endpoint accessible |
| MC-02 | Auto Scaling functional | Scale test |
| MC-03 | Zero downtime during deployment | Monitoring logs |
| MC-04 | All data migrated | Data validation |
| MC-05 | Performance meets SLA | Load testing |

---

## 11. Implementation Guide

### 11.1 Local Development Setup

```bash
# 1. Clone repository
git clone <repository-url>
cd note-summarizer

# 2. Create environment file
cp .env.example .env
# Edit .env with your OpenAI API key

# 3. Build Docker image
docker build -t note-summarizer:latest .

# 4. Run container
docker run -d \
  --name note-summarizer \
  -p 8000:8000 \
  --env-file .env \
  note-summarizer:latest

# 5. Verify health
curl http://localhost:8000/api/v1/health

# 6. Access API documentation
open http://localhost:8000/docs
```

### 11.2 Docker Compose (Development)

```yaml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - LOG_LEVEL=DEBUG
      - ENVIRONMENT=development
    volumes:
      - ./src:/app/src:ro
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 11.3 Implementation Order

1. **Domain Layer**
   - Define `Transcription` entity
   - Create `TranscriptionProvider` interface
   - Create `TranscriptionRepository` interface

2. **Infrastructure Layer**
   - Implement `OpenAIProvider`
   - Implement `InMemoryRepository`

3. **Application Layer**
   - Implement `CreateTranscriptionUseCase`
   - Implement `GetTranscriptionUseCase`

4. **Presentation Layer**
   - Create Pydantic schemas
   - Implement API routes
   - Configure dependencies

5. **Docker & Testing**
   - Create Dockerfile
   - Write unit tests
   - Integration testing

---

## 12. Future Considerations

### Phase 2: Full Feature Set

| Feature | Description | Priority |
|---------|-------------|----------|
| Meeting Summarization | Generate summary from transcription | High |
| Action Items | Extract tasks and assignments | High |
| Decision Tracking | Identify decisions and owners | Medium |
| User Authentication | AWS Cognito integration | High |

### Phase 3: Enterprise Features

| Feature | Description | Priority |
|---------|-------------|----------|
| Workspace Management | Multi-tenant support | High |
| Team Sharing | Collaboration features | Medium |
| Analytics Dashboard | Usage metrics | Low |
| Webhooks | Event notifications | Medium |

### Technical Debt Items

| Item | Description |
|------|-------------|
| Database Migration | Move from in-memory to RDS PostgreSQL |
| Caching Layer | Add Redis for frequently accessed data |
| Async Processing | Queue-based transcription for large files |
| CDN Integration | CloudFront for static assets |

---

## 13. Appendices

### Appendix A: Glossary

| Term | Definition |
|------|------------|
| ALB | Application Load Balancer - AWS service for HTTP/HTTPS load balancing |
| ASG | Auto Scaling Group - AWS feature for automatic instance scaling |
| Clean Architecture | Software design pattern separating business logic from infrastructure |
| LGPD | Lei Geral de Proteção de Dados - Brazilian data protection law |
| RDS | Relational Database Service - AWS managed database service |
| VPC | Virtual Private Cloud - Isolated network in AWS |

### Appendix B: References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Clean Architecture by Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [OpenAI Whisper API](https://platform.openai.com/docs/guides/speech-to-text)

### Appendix C: Related Documents

- [ADR-001: Cloud Provider Selection](adr/ADR-001-cloud-provider.md)
- [ADR-002: Application Framework Selection](adr/ADR-002-application-framework.md)
- [ADR-003: Architecture Pattern Selection](adr/ADR-003-architecture-pattern.md)
- [ADR-004: Containerization Strategy](adr/ADR-004-containerization.md)
- [ADR-005: LLM Provider Selection](adr/ADR-005-llm-provider.md)

---

**Document Control:**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2024-12-14 | Speech AI Team | Initial version |
