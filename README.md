# free-cicd-microservice

A production-ready Python FastAPI microservice with structured JSON logging, automated unit tests, a non-root Docker container, and a 100% free CI/CD pipeline using **GitHub Actions**, **GitHub Container Registry (GHCR)**, and **Render**.

## Project Structure

```text
.
├── app/
│   └── main.py                 # FastAPI app with structured JSON logging
├── tests/
│   └── test_main.py            # Pytest + FastAPI TestClient unit tests
├── .github/
│   └── workflows/
│       └── ci-cd.yml           # GitHub Actions test, build & GHCR push workflow
├── Dockerfile                  # Production Python 3.11-slim non-root container
├── .dockerignore               # Excludes tests, venv, caches, and VCS metadata
├── requirements.txt            # Runtime & test dependencies
└── README.md
```

## API Endpoints

| Method | Path      | Status | Response Body |
| ------ | --------- | ------ | ------------- |
| `GET`  | `/`       | `200`  | `{"service": "free-cicd-microservice", "status": "ok", "version": "v1.0"}` |
| `GET`  | `/health` | `200`  | `{"status": "healthy"}` |
| `GET`  | `/error`  | `500`  | `{"detail": "Simulated internal server error"}` |

All endpoints emit single-line structured JSON logs to `stdout` containing `timestamp`, `level`, `message`, and `endpoint`.

## Local Development & Testing

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
pytest -v
```

Start the API locally:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Docker Usage

Build and run the production image locally:

```bash
docker build -t free-cicd-microservice:latest .
docker run --rm -p 8000:8000 -e PORT=8000 free-cicd-microservice:latest
```

## CI/CD Pipeline (GitHub Actions + GHCR)

The workflow in `.github/workflows/ci-cd.yml` runs on every `push` and `pull_request` targeting `main`:

1. **`test`**: Checks out the code, sets up Python 3.11, installs `requirements.txt`, and executes `pytest -v`.
2. **`build-and-push`** (runs only on `push` to `main` after `test` passes): Logs into `ghcr.io` using `GITHUB_TOKEN`, builds the Docker image, and pushes it to `ghcr.io/<owner>/<repo>` with both `latest` and `<commit-sha>` tags.

## Deploying on Render (Free Tier)

1. Push the repository to a **public** GitHub repo and wait for the `CI/CD Pipeline` workflow to publish the image to GHCR.
2. On GitHub, open the published package under **Packages** and confirm its visibility is **Public** (or add GHCR registry credentials in Render).
3. In the [Render Dashboard](https://dashboard.render.com/), click **New + -> Web Service -> Existing Image**.
4. Set the Image URL to:
   ```text
   ghcr.io/<your-github-username>/free-cicd-microservice:latest
   ```
5. Select the **Free** instance type and set **Health Check Path** to `/health`.
6. Deploy — Render automatically injects `$PORT`, which the container binds to via `${PORT:-8000}`.
