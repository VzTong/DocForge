"""Tách audio từ video bằng ffmpeg (16kHz mono WAV)."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from app.media.transcription.base import TranscriptionError


def is_ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def extract_audio_from_video(
    video_path: Path,
    out_dir: Path,
    *,
    sample_rate: int = 16000,
) -> Path:
    """
    Tách audio từ video → file WAV 16kHz mono.
    Trả về Path tới file audio đã extract.
    """
    if not is_ffmpeg_available():
        raise TranscriptionError(
            "Máy chủ chưa cài ffmpeg. Vui lòng cài ffmpeg rồi thử lại "
            "(Windows: winget install ffmpeg / choco install ffmpeg)."
        )

    if not video_path.is_file():
        raise TranscriptionError(f"Không tìm thấy file video: {video_path.name}")

    out_dir.mkdir(parents=True, exist_ok=True)
    audio_path = out_dir / f"{video_path.stem}_audio.wav"

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(sample_rate),
        "-ac",
        "1",
        str(audio_path),
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 phút
            check=False,
        )
    except subprocess.TimeoutExpired as e:
        raise TranscriptionError(
            "Tách audio quá lâu (timeout). Video có thể quá dài hoặc bị lỗi."
        ) from e
    except FileNotFoundError as e:
        raise TranscriptionError(
            "Không tìm thấy ffmpeg trên hệ thống. Vui lòng cài đặt ffmpeg."
        ) from e

    if result.returncode != 0 or not audio_path.is_file():
        err = (result.stderr or result.stdout or "").strip()
        short_err = err[-500:] if err else "không rõ nguyên nhân"
        raise TranscriptionError(f"ffmpeg tách audio thất bại: {short_err}")

    return audio_path