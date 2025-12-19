# Note Summarizer

A FastAPI service that transcribes audio notes using OpenAI's Whisper API and summarizes them using GPT models.

## Overview

Note Summarizer is a REST API service built with Clean Architecture principles that allows users to:
- Upload audio files for transcription
- Automatically transcribe audio using OpenAI's Whisper API
- Generate intelligent summaries of transcribed content using GPT models
- Support multiple audio formats (MP3, WAV, M4A, OGG)

## Features

- Audio transcription using OpenAI Whisper API
- Text summarization using GPT models
- Support for multiple audio formats
- Clean Architecture design for maintainability and testability
- Async/await support for better performance
- Comprehensive error handling
- Environment-based configuration

## Project Structure

```
final_project/
├── src/
│   ├── domain/           # Enterprise business rules
│   │   ├── entities/     # Domain entities
│   │   └── interfaces/   # Repository and service interfaces
│   ├── application/      # Application business rules
│   │   └── use_cases/    # Application use cases
│   ├── infrastructure/   # External frameworks and tools
│   │   ├── llm/         # LLM client implementations
│   │   └── repositories/ # Data persistence
│   └── presentation/     # Interface adapters
│       ├── api/         # FastAPI routes and dependencies
│       └── schemas/     # Request/response schemas
├── tests/
│   ├── unit/            # Unit tests
│   └── integration/     # Integration tests
└── docs/                # Documentation
```

## Requirements

- Python 3.10 or higher
- OpenAI API key

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd final_project
```

2. Install Poetry (if not installed):
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. Install dependencies:
```bash
poetry install
```

4. Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

5. Add your OpenAI API key to the `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

## Configuration

All configuration is managed through environment variables. See `.env.example` for available options:

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Whisper model to use (default: whisper-1)
- `MAX_AUDIO_SIZE_MB`: Maximum audio file size in MB (default: 25)
- `SUPPORTED_FORMATS`: Comma-separated list of supported audio formats
- `DEFAULT_LANGUAGE`: Default language for transcription (default: en)
- `LOG_LEVEL`: Logging level (default: INFO)
- `ENVIRONMENT`: Application environment (default: development)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)

## Usage

### Running the Application

Start the development server:
```bash
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Or with Docker:
```bash
docker-compose up -d
```

The API will be available at `http://localhost:8000`.

### API Documentation

Once the server is running, you can access:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Development

### Running Tests

Run all tests:
```bash
poetry run pytest
```

Run tests with coverage:
```bash
poetry run pytest --cov=src --cov-report=html
```

### Code Quality

Format and lint code:
```bash
poetry run ruff check src/ tests/
poetry run ruff format src/ tests/
```

Type checking:
```bash
poetry run mypy src/
```

## Architecture

This project follows Clean Architecture principles:

1. **Domain Layer**: Core business logic and entities
2. **Application Layer**: Use cases and application-specific business rules
3. **Infrastructure Layer**: External services, databases, and frameworks
4. **Presentation Layer**: API endpoints, request/response handling

### Benefits

- Independent of frameworks
- Testable business logic
- Independent of UI
- Independent of database
- Independent of external services

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
