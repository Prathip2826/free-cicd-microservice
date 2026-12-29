import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Union

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse

LANDING_PAGE = (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")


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


def wants_html(request: Request) -> bool:
    """Return True when the client is a browser explicitly asking for HTML."""
    return "text/html" in request.headers.get("accept", "")


@app.get("/", response_model=None)
def read_root(request: Request) -> Union[dict[str, str], HTMLResponse]:
    if wants_html(request):
        logger.info("Landing page requested", extra={"endpoint": "/"})
        return HTMLResponse(content=LANDING_PAGE)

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
