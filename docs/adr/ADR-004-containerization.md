# ADR-004: Containerization Strategy

## Status

**Accepted**

## Date

2024-12-14

## Context

Speech AI needs to containerize the Note Summarizer application for consistent deployment across environments (local development, staging, production on AWS). The containerization strategy must support easy local development and seamless deployment to EC2 instances.

### Requirements

1. **Consistency**: Same behavior across all environments
2. **Portability**: Run on any system with container runtime
3. **Simplicity**: Easy to build and deploy
4. **Security**: Run as non-root user, minimal attack surface
5. **Size**: Reasonably small image for fast deployments
6. **AWS Compatibility**: Work with EC2 and Docker

## Decision Drivers

- Need for consistent deployments across environments
- Team familiarity with containerization tools
- AWS EC2 deployment target
- Development workflow efficiency

## Considered Options

### Option 1: Docker with Multi-Stage Build

**Pros:**
- Industry standard for containerization
- Multi-stage builds reduce final image size
- Excellent tooling and documentation
- Native support on EC2
- Docker Compose for local development
- Easy to implement health checks

**Cons:**
- Requires Docker installation on development machines
- Some learning curve for team members new to Docker

### Option 2: Docker with Single-Stage Build

**Pros:**
- Simpler Dockerfile
- Easier to debug
- Faster build times

**Cons:**
- Larger final image
- Build dependencies included in production image
- Less secure

### Option 3: Podman

**Pros:**
- Daemonless architecture
- Rootless by default
- Compatible with Docker images

**Cons:**
- Less widespread adoption
- Some tooling incompatibilities
- Team would need to learn new tool
- Less AWS native support

### Option 4: AWS ECS with Fargate

**Pros:**
- Serverless container management
- No EC2 management needed

**Cons:**
- Higher complexity for simple deployments
- Higher cost for small workloads
- Overkill for this project scope
- Not aligned with EC2 + Auto Scaling requirement

## Decision

**We will use Docker with multi-stage builds for containerization.**

## Rationale

1. **Industry Standard**: Docker is the de facto standard for containerization, ensuring broad compatibility and extensive documentation.

2. **Multi-Stage Benefits**:
   - Smaller production images (no build tools)
   - Faster deployments
   - Reduced attack surface
   - Clear separation between build and runtime

3. **AWS Integration**: Docker runs natively on Amazon Linux 2 EC2 instances, simplifying the deployment process.

4. **Developer Experience**: Docker Compose enables consistent local development environments that mirror production.

5. **Simplicity**: Straightforward deployment to EC2 using Docker commands or simple scripts.

## Consequences

### Positive

- Consistent behavior across all environments
- Small production images (~150-200MB)
- Easy local development with Docker Compose
- Simple deployment to EC2
- Built-in health check support

### Negative

- Team needs Docker knowledge
- Slight overhead compared to bare metal
- Additional layer of complexity

## Implementation Details

### Dockerfile Structure

```dockerfile
# Build stage - install dependencies
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Runtime stage - minimal production image
FROM python:3.11-slim as runtime

WORKDIR /app

# Create non-root user for security
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash appuser

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder and install
COPY --from=builder /app/wheels /wheels
RUN pip install --no-cache /wheels/*

# Copy application code
COPY --chown=appuser:appgroup src/ ./src/

# Switch to non-root user
USER appuser

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000

# Expose application port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run application
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose for Development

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
      - ENVIRONMENT=development
      - LOG_LEVEL=DEBUG
    volumes:
      - ./src:/app/src:ro  # Hot reload in development
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### .dockerignore

```
# Git
.git
.gitignore

# Python
__pycache__
*.py[cod]
*$py.class
*.so
.Python
.venv
venv/
ENV/

# IDE
.idea
.vscode
*.swp
*.swo

# Testing
.pytest_cache
.coverage
htmlcov/
.tox

# Documentation
docs/
*.md
!README.md

# Docker
Dockerfile*
docker-compose*
.docker

# Misc
.env
.env.*
!.env.example
```

### Build Commands

```bash
# Build production image
docker build -t note-summarizer:latest .

# Build with specific tag
docker build -t note-summarizer:v1.0.0 .

# Run container
docker run -d \
  --name note-summarizer \
  -p 8000:8000 \
  -e OPENAI_API_KEY=${OPENAI_API_KEY} \
  note-summarizer:latest

# Run with Docker Compose (development)
docker-compose up -d

# View logs
docker logs -f note-summarizer

# Stop container
docker stop note-summarizer
```

### EC2 Deployment

```bash
# On EC2 instance (Amazon Linux 2)

# Install Docker
sudo yum update -y
sudo amazon-linux-extras install docker -y
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ec2-user

# Pull and run image
docker pull your-registry/note-summarizer:latest
docker run -d \
  --name note-summarizer \
  --restart unless-stopped \
  -p 8000:8000 \
  -e OPENAI_API_KEY=${OPENAI_API_KEY} \
  your-registry/note-summarizer:latest
```

## Security Considerations

| Aspect | Implementation |
|--------|----------------|
| Non-root user | Application runs as `appuser` (UID 1000) |
| Minimal base | Using `python:3.11-slim` instead of full image |
| No secrets in image | Secrets passed via environment variables |
| Health checks | Built-in monitoring capability |
| Read-only volumes | Source mounted as read-only in development |

## Image Size Optimization

| Technique | Benefit |
|-----------|---------|
| Multi-stage build | No build tools in final image |
| Slim base image | Smaller than full Python image |
| `--no-cache-dir` | No pip cache in image |
| Minimal apt packages | Only runtime essentials |
| .dockerignore | Excludes unnecessary files |

Expected final image size: ~150-200MB

## References

- [Docker Documentation](https://docs.docker.com/)
- [Docker Multi-Stage Builds](https://docs.docker.com/build/building/multi-stage/)
- [Python Docker Best Practices](https://docs.docker.com/language/python/)
- [AWS Docker on EC2](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/docker-basics.html)

## Related Decisions

- [ADR-001: Cloud Provider Selection](ADR-001-cloud-provider.md)
- [ADR-002: Application Framework Selection](ADR-002-application-framework.md)
