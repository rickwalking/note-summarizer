#!/bin/bash
# User Data Script for Note Summarizer EC2 Instances

set -e

# Update and install Docker
dnf update -y
dnf install -y docker
systemctl start docker
systemctl enable docker

# Create app directory and environment file
mkdir -p /opt/note-summarizer
cat > /opt/note-summarizer/.env <<EOF
OPENAI_API_KEY=${openai_api_key}
OPENAI_MODEL=whisper-1
MAX_AUDIO_SIZE_MB=25
SUPPORTED_FORMATS=mp3,wav,m4a,ogg
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
EOF
chmod 600 /opt/note-summarizer/.env

# Pull and run container
docker pull ${container_image} || true
docker run -d \
  --name note-summarizer \
  --restart unless-stopped \
  -p 8000:8000 \
  --env-file /opt/note-summarizer/.env \
  ${container_image}

echo "Container started successfully"
