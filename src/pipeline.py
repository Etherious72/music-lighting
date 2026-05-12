from __future__ import annotations

from pathlib import Path

from src.audio_extractor import extract_audio_features
from src.config import PipelineConfig
from src.exporters.csv_exporter import export_csv
from src.exporters.json_exporter import export_json
from src.fusion_engine import fuse_frame
from src.input_loader import load_inputs
from src.models import FrameRecord, SegmentRecord, Timeline, TimelineMeta
from src.smoother import EmaSmoother
from src.style_mapper import ModeState, map_mode
from src.video_extractor import extract_video_features


def _build_segments(frames: list[FrameRecord]) -> list[SegmentRecord]:
    if not frames:
        return []
    segments: list[SegmentRecord] = []
    start = frames[0].t_ms
    mode = frames[0].mode
    prev_t = frames[0].t_ms
    for frame in frames[1:]:
        if frame.mode != mode:
            segments.append(SegmentRecord(start_ms=start, end_ms=prev_t, mode=mode))
            start = frame.t_ms
            mode = frame.mode
        prev_t = frame.t_ms
    segments.append(SegmentRecord(start_ms=start, end_ms=prev_t, mode=mode))
    return segments


def generate_timeline(video_file: str, audio_file: str, config: PipelineConfig | None = None) -> Timeline:
    cfg = config or PipelineConfig()
    ctx = load_inputs(video_file, audio_file, cfg.frame_ms)

    video_features = extract_video_features(ctx.video_path, ctx.frame_times_ms)
    audio_features = extract_audio_features(ctx.audio_path, ctx.frame_times_ms)
    if len(video_features) != len(audio_features):
        n = min(len(video_features), len(audio_features))
        video_features = video_features[:n]
        audio_features = audio_features[:n]
        frame_times = ctx.frame_times_ms[:n]
    else:
        frame_times = ctx.frame_times_ms

    mode_state = ModeState()
    smoother = EmaSmoother(alpha=0.35)
    frames: list[FrameRecord] = []

    for t_ms, vf, af in zip(frame_times, video_features, audio_features):
        mode = map_mode(
            energy=float(af.get("energy", 0.0)),
            state=mode_state,
            groove_enter=cfg.groove_enter,
            hype_enter=cfg.hype_enter,
            hysteresis_delta=cfg.hysteresis_delta,
        )
        fused = fuse_frame(vf, af, cfg.video_weight, cfg.audio_weight, mode)
        sr, sg, sb = smoother.smooth_rgb(float(fused["r"]), float(fused["g"]), float(fused["b"]))
        sbr = smoother.smooth_brightness(float(fused["brightness"]), step_limit=0.08)

        frames.append(
            FrameRecord(
                t_ms=int(t_ms),
                r=int(round(sr)),
                g=int(round(sg)),
                b=int(round(sb)),
                brightness=max(0.0, min(1.0, float(sbr))),
                mode=mode,
                energy=max(0.0, min(1.0, float(fused["energy"]))),
            )
        )

    return Timeline(
        meta=TimelineMeta.create(
            fps=cfg.fps,
            duration_ms=ctx.duration_ms,
            video_weight=cfg.video_weight,
            audio_weight=cfg.audio_weight,
        ),
        frames=frames,
        segments=_build_segments(frames),
    )


def run_pipeline(video_file: str, audio_file: str, output_dir: str, config: PipelineConfig | None = None) -> tuple[Path, Path]:
    timeline = generate_timeline(video_file=video_file, audio_file=audio_file, config=config)

    out_dir = Path(output_dir)
    json_path = out_dir / "timeline.json"
    csv_path = out_dir / "timeline.csv"
    export_json(timeline, json_path)
    export_csv(timeline, csv_path)
    return json_path, csv_path
