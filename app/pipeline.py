from __future__ import annotations

import subprocess
import time
from pathlib import Path


def _run_ffmpeg(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def generate_mock_video(job_id: str, artifact_dir: str, duration_secs: int) -> Path:
    Path(artifact_dir).mkdir(parents=True, exist_ok=True)
    video_path = Path(artifact_dir) / f"{job_id}_video.mp4"
    audio_path = Path(artifact_dir) / f"{job_id}_tts.wav"
    out_path = Path(artifact_dir) / f"{job_id}_mixed.mp4"

    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x4455AA:s=512x288:d={duration_secs}",
            str(video_path),
        ]
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=440:duration={duration_secs}",
            str(audio_path),
        ]
    )
    _run_ffmpeg(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(audio_path),
            "-shortest",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            str(out_path),
        ]
    )
    return out_path


def generate_with_retries(job_id: str, artifact_dir: str, duration_secs: int, retries: int = 3) -> Path:
    last_err: Exception | None = None
    for _ in range(retries):
        try:
            return generate_mock_video(job_id, artifact_dir, duration_secs)
        except Exception as err:  # noqa: BLE001
            last_err = err
            time.sleep(1)
    raise RuntimeError(f"Video generation failed after {retries} retries: {last_err}")
