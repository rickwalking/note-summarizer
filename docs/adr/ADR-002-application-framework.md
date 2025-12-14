# ADR-002: Application Framework Selection

## Status

**Accepted**

## Date

2024-12-14

## Context

Speech AI needs to select a Python web framework for building the Note Summarizer API. The framework must support REST API development, async operations for LLM integration, and provide good developer experience with automatic documentation.

### Requirements

1. **REST API Support**: Build clean RESTful endpoints
2. **Async Operations**: Support for async/await for LLM API calls
3. **Type Safety**: Strong typing support for maintainability
4. **Documentation**: Automatic API documentation (OpenAPI/Swagger)
5. **Performance**: Handle concurrent requests efficiently
6. **Learning Curve**: Easy for team to adopt
7. **Community**: Active community and good documentation

## Decision Drivers

- Need for async support (LLM calls can be slow)
- Automatic OpenAPI documentation requirement
- Team productivity and developer experience
- Integration with Pydantic for validation

## Considered Options

### Option 1: FastAPI

**Pros:**
- Native async/await support
- Automatic OpenAPI documentation generation
- Built-in Pydantic integration for validation
- Excellent performance (one of the fastest Python frameworks)
- Strong type hints support
- Modern Python features (3.7+)
- Active community and rapid development
- Dependency injection system built-in

**Cons:**
- Relatively newer framework (2018)
- Smaller ecosystem compared to Flask/Django
- Less battle-tested in enterprise environments

### Option 2: Flask

**Pros:**
- Mature and well-established (2010)
- Large ecosystem of extensions
- Simple and flexible
- Extensive documentation
- Battle-tested in production

**Cons:**
- No native async support (requires extensions)
- No built-in OpenAPI documentation
- Manual validation setup required
- More boilerplate code

### Option 3: Django REST Framework

**Pros:**
- Full-featured framework
- Excellent admin interface
- Mature ORM
- Strong security features
- Large community

**Cons:**
- Heavyweight for API-only projects
- Steep learning curve
- Overkill for simple APIs
- No native async support until Django 4.1
- More opinionated architecture

### Option 4: Starlette

**Pros:**
- Lightweight and fast
- Native async support
- FastAPI is built on top of it
- Minimal dependencies

**Cons:**
- More low-level (less batteries included)
- Manual validation required
- No automatic documentation
- More code to write

## Decision

**We will use FastAPI as the application framework for Note Summarizer.**

## Rationale

1. **Async Native**: FastAPI's native async support is essential for making non-blocking calls to the OpenAI Whisper API. This ensures the API can handle multiple concurrent transcription requests efficiently.

2. **Automatic Documentation**: FastAPI automatically generates OpenAPI (Swagger) documentation from code, satisfying the requirement for well-documented routes without additional effort.

3. **Pydantic Integration**: FastAPI's tight integration with Pydantic provides:
   - Request/response validation
   - Automatic type coercion
   - Clear schema definitions
   - Excellent error messages

4. **Type Safety**: Strong type hints throughout the codebase improve:
   - IDE support and autocomplete
   - Early error detection
   - Code maintainability
   - Self-documenting code

5. **Performance**: FastAPI is one of the fastest Python frameworks available, built on Starlette and Uvicorn.

6. **Developer Experience**: Modern, pythonic API design leads to:
   - Less boilerplate code
   - Faster development
   - Easier testing
   - Clear code structure

## Consequences

### Positive

- Automatic OpenAPI documentation at `/docs` (Swagger UI) and `/redoc`
- Built-in request validation with clear error messages
- Excellent IDE support with type hints
- Easy async implementation for LLM calls
- Clean, maintainable code
- Fast API responses

### Negative

- Team needs to learn FastAPI specifics
- Smaller ecosystem than Flask/Django
- Some edge cases may lack documentation

### Technical Implementation

```python
# Example endpoint structure
from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="Note Summarizer API",
    description="Audio transcription service",
    version="1.0.0"
)

class TranscriptionResponse(BaseModel):
    """Response model with automatic OpenAPI documentation."""
    id: str
    text: str
    language: str
    duration_seconds: float

@app.post("/api/v1/transcriptions", response_model=TranscriptionResponse)
async def create_transcription(audio_file: UploadFile):
    """
    Create a new transcription from an audio file.

    - **audio_file**: Audio file in mp3, wav, m4a, or ogg format
    """
    # Implementation here
    pass
```

## Implementation Notes

1. **Project Setup**
   ```bash
   pip install fastapi uvicorn pydantic-settings python-multipart
   ```

2. **Key Dependencies**
   - `fastapi`: Web framework
   - `uvicorn`: ASGI server
   - `pydantic-settings`: Configuration management
   - `python-multipart`: File upload support
   - `httpx`: Async HTTP client for LLM calls

3. **Documentation URLs**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`
   - OpenAPI JSON: `http://localhost:8000/openapi.json`

4. **Best Practices**
   - Use dependency injection for services
   - Create response models for all endpoints
   - Use async functions for I/O operations
   - Organize routes in separate modules

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Starlette Documentation](https://www.starlette.io/)
- [ASGI Specification](https://asgi.readthedocs.io/)

## Related Decisions

- [ADR-003: Architecture Pattern Selection](ADR-003-architecture-pattern.md)
- [ADR-005: LLM Provider Selection](ADR-005-llm-provider.md)
