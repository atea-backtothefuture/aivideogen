from __future__ import annotations

from queue import Empty, Queue
from threading import Event, Thread

from app.config import Settings
from app.models import JobStatus
from app.pipeline import generate_with_retries
from app.store import JobStore
from app.youtube import upload_with_retries


class JobWorker:
    def __init__(self, store: JobStore, settings: Settings) -> None:
        self.store = store
        self.settings = settings
        self.queue: Queue[str] = Queue()
        self.stop_event = Event()
        self.thread = Thread(target=self._run, daemon=True)

    def start(self) -> None:
        if not self.thread.is_alive():
            self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.thread.is_alive():
            self.thread.join(timeout=2)

    def enqueue(self, job_id: str) -> None:
        self.queue.put(job_id)

    def _run(self) -> None:
        while not self.stop_event.is_set():
            try:
                job_id = self.queue.get(timeout=0.5)
            except Empty:
                continue
            self._process_job(job_id)

    def _process_job(self, job_id: str) -> None:
        job = self.store.get_job(job_id)
        if not job:
            return
        try:
            self.store.update_job(job_id, status=JobStatus.generating, progress=10)
            artifact = generate_with_retries(
                job_id=job_id,
                artifact_dir=self.settings.artifact_dir,
                duration_secs=job["duration_secs"],
            )
            self.store.update_job(job_id, progress=70, artifact_path=str(artifact))

            self.store.update_job(job_id, status=JobStatus.uploading, progress=85)
            youtube_url = upload_with_retries(job_id=job_id, prompt=job["prompt"])
            self.store.update_job(
                job_id,
                status=JobStatus.complete,
                progress=100,
                youtube_url=youtube_url,
            )
        except Exception as err:  # noqa: BLE001
            self.store.update_job(
                job_id,
                status=JobStatus.error,
                progress=100,
                error_message=str(err),
            )
