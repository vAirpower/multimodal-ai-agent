# Backend Dockerfile for Multimodal AI Agent
# Multi-stage build for optimized production image

# Stage 1: Base python image with dependencies
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    libpq-dev \
    build-essential \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 - && \
    ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry

# Stage 2: Dependencies installation
FROM base as dependencies

WORKDIR /app

# Copy dependency files
COPY pyproject.toml poetry.lock* requirements*.txt ./

# Install dependencies
RUN if [ -f "poetry.lock" ]; then \
        poetry install --no-root --only main; \
    else \
        pip install --no-cache-dir -r requirements-base.txt; \
    fi

# Stage 3: Application
FROM base as runtime

WORKDIR /app

# Create non-root user with home directory
RUN groupadd -r appuser && useradd -r -g appuser -m -d /home/appuser appuser

# Copy installed dependencies from dependencies stage
COPY --from=dependencies /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=dependencies /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Create necessary directories and ensure appuser owns its home directory
RUN mkdir -p /app/logs /app/data /app/uploads /home/appuser/.mem0 && \
    chown -R appuser:appuser /app /home/appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Run the application with Socket.io support
CMD ["uvicorn", "api.app:socket_app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
