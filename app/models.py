from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    generating = "generating"
    uploading = "uploading"
    complete = "complete"
    error = "error"


class GenerateVideoRequest(BaseModel):
    prompt: str = Field(min_length=100, max_length=2000)
    duration_secs: int = Field(default=20)


class GenerateVideoResponse(BaseModel):
    job_id: str
    status: JobStatus


class JobStatusResponse(BaseModel):
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    youtube_url: str | None = None
    error_message: str | None = None
