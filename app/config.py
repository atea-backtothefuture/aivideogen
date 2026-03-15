from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_keys: set[str]
    rate_limit_per_minute: int = 5
    prompt_min_len: int = 100
    prompt_max_len: int = 2000
    fixed_duration_secs: int = 20
    data_dir: str = "data"
    db_path: str = "data/jobs.sqlite3"
    artifact_dir: str = "data/artifacts"
    use_mock_pipeline: bool = True
    youtube_upload_enabled: bool = False



def load_settings() -> Settings:
    raw_keys = os.getenv("VIDEOGEN_API_KEYS", "dev-key")
    api_keys = {k.strip() for k in raw_keys.split(",") if k.strip()}
    use_mock = os.getenv("VIDEOGEN_USE_MOCK_PIPELINE", "1") == "1"
    youtube_upload_enabled = os.getenv("VIDEOGEN_ENABLE_YOUTUBE_UPLOAD", "0") == "1"
    rate_limit = int(os.getenv("VIDEOGEN_RATE_LIMIT_PER_MINUTE", "5"))
    return Settings(
        api_keys=api_keys,
        rate_limit_per_minute=rate_limit,
        db_path=os.getenv("VIDEOGEN_DB_PATH", "data/jobs.sqlite3"),
        data_dir=os.getenv("VIDEOGEN_DATA_DIR", "data"),
        artifact_dir=os.getenv("VIDEOGEN_ARTIFACT_DIR", "data/artifacts"),
        use_mock_pipeline=use_mock,
        youtube_upload_enabled=youtube_upload_enabled,
    )
