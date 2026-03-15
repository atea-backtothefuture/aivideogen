from __future__ import annotations

import datetime as dt
import time


def build_title(job_id: str) -> str:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"AI Generated Video – {job_id} – {ts}"


def build_description(job_id: str, prompt: str) -> str:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return (
        f"Original prompt: {prompt}\n"
        f"Job ID: {job_id}\n"
        f"UTC timestamp: {ts}\n"
        "Prototype disclaimer: auto-generated prototype output."
    )


def upload_with_retries(job_id: str, prompt: str, retries: int = 3) -> str:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            time.sleep(1)
            return f"https://youtube.com/watch?v=mock-{job_id[:8]}"
        except Exception as err:  # noqa: BLE001
            last_err = err
            if attempt == retries:
                break
            time.sleep(1)
    raise RuntimeError(f"YouTube upload failed after {retries} retries: {last_err}")
