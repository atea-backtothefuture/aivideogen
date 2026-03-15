from __future__ import annotations

from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException

from app.config import Settings, load_settings
from app.models import GenerateVideoRequest, GenerateVideoResponse, JobStatus, JobStatusResponse
from app.security import RateLimiter, extract_api_key, validate_api_key
from app.store import JobStore
from app.worker import JobWorker

settings: Settings = load_settings()
store = JobStore(settings.db_path)
rate_limiter = RateLimiter(settings.rate_limit_per_minute)
worker = JobWorker(store, settings)


@asynccontextmanager
async def lifespan(_: FastAPI):
    worker.start()
    yield
    worker.stop()


app = FastAPI(title="VideoGen API Service", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate-video", response_model=GenerateVideoResponse, status_code=202)
def generate_video(
    payload: GenerateVideoRequest,
    x_api_key: str | None = Depends(extract_api_key),
) -> GenerateVideoResponse:
    api_key = validate_api_key(x_api_key, settings.api_keys)
    rate_limiter.check(api_key)
    if payload.duration_secs != settings.fixed_duration_secs:
        raise HTTPException(status_code=422, detail="duration_secs must be 20 for prototype v1")

    job_id = str(uuid4())
    store.create_job(job_id=job_id, prompt=payload.prompt, duration_secs=payload.duration_secs)
    worker.enqueue(job_id)
    return GenerateVideoResponse(job_id=job_id, status=JobStatus.queued)


@app.get("/status/{job_id}", response_model=JobStatusResponse)
def get_status(job_id: str, x_api_key: str | None = Depends(extract_api_key)) -> JobStatusResponse:
    api_key = validate_api_key(x_api_key, settings.api_keys)
    rate_limiter.check(api_key)
    row = store.get_job(job_id)
    if not row:
        raise HTTPException(status_code=404, detail="job_id not found")

    return JobStatusResponse(
        status=JobStatus(row["status"]),
        progress=row["progress"],
        youtube_url=row["youtube_url"],
        error_message=row["error_message"],
    )
