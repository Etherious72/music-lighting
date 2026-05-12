from dataclasses import dataclass


@dataclass(frozen=True)
class PipelineConfig:
    fps: int = 10
    video_weight: float = 0.7
    audio_weight: float = 0.3
    calm_enter: float = 0.0
    groove_enter: float = 0.45
    hype_enter: float = 0.72
    hysteresis_delta: float = 0.08

    @property
    def frame_ms(self) -> int:
        return int(1000 / self.fps)
