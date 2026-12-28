import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException


class JsonLogFormatter(logging.Formatter):
    """Format log records as single-line structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        log_payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "endpoint": getattr(record, "endpoint", None),
        }
        return json.dumps(log_payload)


def configure_logger() -> logging.Logger:
    """Configure and return the application JSON logger."""
    app_logger = logging.getLogger("free-cicd-microservice")
    app_logger.setLevel(logging.INFO)
    app_logger.propagate = False

    if not app_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonLogFormatter())
        app_logger.addHandler(handler)

    return app_logger


logger = configure_logger()

app = FastAPI(
    title="free-cicd-microservice",
    version="v1.0",
    description="Production-ready Python FastAPI microservice with automated CI/CD.",
)


@app.get("/")
def read_root() -> dict[str, str]:
    logger.info("Root endpoint requested", extra={"endpoint": "/"})
    return {
        "service": "free-cicd-microservice",
        "status": "ok",
        "version": "v1.0",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    logger.info("Health check passed", extra={"endpoint": "/health"})
    return {"status": "healthy"}


@app.get("/error")
def trigger_error() -> None:
    logger.error(
        "Database connection failed while processing request",
        extra={"endpoint": "/error"},
    )
    raise HTTPException(
        status_code=500,
        detail="Simulated internal server error",
    )
