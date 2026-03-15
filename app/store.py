from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.models import JobStatus


class JobStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _initialize(self) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    prompt TEXT NOT NULL,
                    duration_secs INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    progress INTEGER NOT NULL DEFAULT 0,
                    youtube_url TEXT,
                    error_message TEXT,
                    artifact_path TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def create_job(self, job_id: str, prompt: str, duration_secs: int) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO jobs (job_id, prompt, duration_secs, status, progress)
                VALUES (?, ?, ?, ?, ?)
                """,
                (job_id, prompt, duration_secs, JobStatus.queued.value, 0),
            )

    def update_job(
        self,
        job_id: str,
        *,
        status: JobStatus | None = None,
        progress: int | None = None,
        youtube_url: str | None = None,
        error_message: str | None = None,
        artifact_path: str | None = None,
    ) -> None:
        updates: list[str] = ["updated_at = CURRENT_TIMESTAMP"]
        params: list[object] = []
        if status is not None:
            updates.append("status = ?")
            params.append(status.value)
        if progress is not None:
            updates.append("progress = ?")
            params.append(progress)
        if youtube_url is not None:
            updates.append("youtube_url = ?")
            params.append(youtube_url)
        if error_message is not None:
            updates.append("error_message = ?")
            params.append(error_message)
        if artifact_path is not None:
            updates.append("artifact_path = ?")
            params.append(artifact_path)

        params.append(job_id)
        with self._conn() as conn:
            conn.execute(
                f"UPDATE jobs SET {', '.join(updates)} WHERE job_id = ?",
                params,
            )

    def get_job(self, job_id: str) -> dict | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            return dict(row) if row else None
