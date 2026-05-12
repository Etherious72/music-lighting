from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class InputContext:
    video_path: Path
    audio_path: Path
    duration_ms: int
    frame_times_ms: list[int]


def _ensure_file(path: Path, kind: str) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"{kind} file not found: {path}")


def _get_video_duration_ms(video_path: Path) -> int:
    try:
        import cv2  # type: ignore
    except ImportError as exc:
        raise RuntimeError("OpenCV is required for video duration detection") from exc

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"cannot open video file: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()

    if fps <= 0 or frame_count <= 0:
        raise ValueError("invalid video metadata (fps/frame_count)")
    return int((frame_count / fps) * 1000)


def _get_audio_duration_ms(audio_path: Path) -> int:
    try:
        import librosa  # type: ignore
    except ImportError as exc:
        raise RuntimeError("librosa is required for audio duration detection") from exc

    duration_seconds = float(librosa.get_duration(path=str(audio_path)))
    if duration_seconds <= 0:
        raise ValueError("invalid audio duration")
    return int(duration_seconds * 1000)


def build_frame_times(duration_ms: int, frame_ms: int) -> list[int]:
    if duration_ms <= 0:
        raise ValueError("duration_ms must be > 0")
    if frame_ms <= 0:
        raise ValueError("frame_ms must be > 0")

    frame_times = list(range(0, duration_ms, frame_ms))
    if not frame_times:
        frame_times = [0]
    return frame_times


def load_inputs(video_file: str, audio_file: str, frame_ms: int) -> InputContext:
    video_path = Path(video_file)
    audio_path = Path(audio_file)
    _ensure_file(video_path, "video")
    _ensure_file(audio_path, "audio")

    video_duration_ms = _get_video_duration_ms(video_path)
    audio_duration_ms = _get_audio_duration_ms(audio_path)
    duration_ms = min(video_duration_ms, audio_duration_ms)
    if duration_ms <= 0:
        raise ValueError("combined duration must be > 0")

    return InputContext(
        video_path=video_path,
        audio_path=audio_path,
        duration_ms=duration_ms,
        frame_times_ms=build_frame_times(duration_ms, frame_ms),
    )
