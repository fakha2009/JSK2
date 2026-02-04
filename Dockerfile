# Use Python 3.11 slim as the base image
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_VERSION=1.5.1

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install "poetry==$POETRY_VERSION"

# Copy only requirements to cache them in docker layer
COPY poetry.lock pyproject.toml /app/

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root --without dev

# Copy the rest of the application
COPY . .

# Install the project
RUN poetry install --no-interaction --no-ansi --no-dev

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "jysk_system.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Development stage
FROM base as development

# Install development dependencies
RUN poetry install --no-interaction --no-ansi --with dev

# Production stage
FROM base as production

# Copy from base
COPY --from=base /app /app

# Run as non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Command to run the application
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-c", "gunicorn_conf.py", "jysk_system.main:app"]
