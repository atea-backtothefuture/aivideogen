from __future__ import annotations

import os
import time
from pathlib import Path

from fastapi.testclient import TestClient

os.environ["VIDEOGEN_DB_PATH"] = "data/test_jobs.sqlite3"
os.environ["VIDEOGEN_ARTIFACT_DIR"] = "data/test_artifacts"
os.environ["VIDEOGEN_API_KEYS"] = "test-key"

from app.main import app  # noqa: E402


client = TestClient(app)


def setup_module() -> None:
    Path("data/test_jobs.sqlite3").unlink(missing_ok=True)


def test_generate_and_poll_status() -> None:
    prompt = "x" * 120
    response = client.post(
        "/generate-video",
        headers={"X-API-Key": "test-key"},
        json={"prompt": prompt, "duration_secs": 20},
    )
    assert response.status_code == 202
    body = response.json()
    assert body["status"] == "queued"

    job_id = body["job_id"]
    final = None
    for _ in range(20):
        status = client.get(f"/status/{job_id}", headers={"X-API-Key": "test-key"})
        assert status.status_code == 200
        payload = status.json()
        if payload["status"] in {"complete", "error"}:
            final = payload
            break
        time.sleep(0.3)

    assert final is not None
    assert final["status"] == "complete"
    assert final["youtube_url"].startswith("https://youtube.com/watch?v=mock-")


def test_validation_rejects_wrong_duration() -> None:
    response = client.post(
        "/generate-video",
        headers={"X-API-Key": "test-key"},
        json={"prompt": "x" * 130, "duration_secs": 30},
    )
    assert response.status_code == 422
