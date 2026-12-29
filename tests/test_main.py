import json
import logging
import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Ensure project root is importable when running `pytest` directly.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import JsonLogFormatter, app, logger  # noqa: E402

client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body == {
        "service": "free-cicd-microservice",
        "status": "ok",
        "version": "v1.0",
    }
    assert body["version"] == "v1.0"


def test_root_serves_landing_page_to_browsers() -> None:
    response = client.get("/", headers={"Accept": "text/html,application/xhtml+xml"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "free-cicd-microservice" in response.text


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_error_endpoint() -> None:
    captured_records: list[logging.LogRecord] = []

    class MemoryHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured_records.append(record)

    handler = MemoryHandler()
    logger.addHandler(handler)
    try:
        response = client.get("/error")
    finally:
        logger.removeHandler(handler)

    assert response.status_code == 500
    assert response.json() == {"detail": "Simulated internal server error"}

    assert len(captured_records) == 1
    formatted = json.loads(JsonLogFormatter().format(captured_records[0]))
    assert formatted["level"] == "ERROR"
    assert formatted["endpoint"] == "/error"
    assert "timestamp" in formatted
    assert "database" in formatted["message"].lower()
