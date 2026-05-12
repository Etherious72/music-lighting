from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class TimelineMeta:
    version: str
    fps: int
    duration_ms: int
    video_weight: float
    audio_weight: float
    generated_at: str

    @staticmethod
    def create(fps: int, duration_ms: int, video_weight: float, audio_weight: float) -> "TimelineMeta":
        return TimelineMeta(
            version="1.0.0",
            fps=fps,
            duration_ms=duration_ms,
            video_weight=video_weight,
            audio_weight=audio_weight,
            generated_at=datetime.now(timezone.utc).isoformat(),
        )


@dataclass
class FrameRecord:
    t_ms: int
    r: int
    g: int
    b: int
    brightness: float
    mode: str
    energy: float

    def validate(self) -> None:
        if self.t_ms < 0:
            raise ValueError("t_ms must be >= 0")
        for value, name in ((self.r, "r"), (self.g, "g"), (self.b, "b")):
            if value < 0 or value > 255:
                raise ValueError(f"{name} out of range: {value}")
        if self.brightness < 0.0 or self.brightness > 1.0:
            raise ValueError(f"brightness out of range: {self.brightness}")
        if self.mode not in {"calm", "groove", "hype"}:
            raise ValueError(f"invalid mode: {self.mode}")
        if self.energy < 0.0 or self.energy > 1.0:
            raise ValueError(f"energy out of range: {self.energy}")


@dataclass
class SegmentRecord:
    start_ms: int
    end_ms: int
    mode: str


@dataclass
class Timeline:
    meta: TimelineMeta
    frames: list[FrameRecord]
    segments: list[SegmentRecord]

    def validate(self) -> None:
        if self.meta.fps <= 0:
            raise ValueError("fps must be > 0")
        prev_t = -1
        for frame in self.frames:
            frame.validate()
            if frame.t_ms <= prev_t:
                raise ValueError("frame timestamps must be strictly increasing")
            prev_t = frame.t_ms

    def to_dict(self) -> dict[str, Any]:
        return {
            "meta": asdict(self.meta),
            "frames": [asdict(frame) for frame in self.frames],
            "segments": [asdict(segment) for segment in self.segments],
        }
