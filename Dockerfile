FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Create a non-root user and group
RUN groupadd --system appuser && \
    useradd --system --gid appuser --no-create-home appuser

# Install Python dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source with non-root ownership
COPY --chown=appuser:appuser app ./app

USER appuser

EXPOSE 8000

# Shell form enables Render's dynamic $PORT variable with a fallback to 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
