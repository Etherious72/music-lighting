from __future__ import annotations

from pathlib import Path


def extract_audio_features(audio_path: Path, frame_times_ms: list[int]) -> list[dict[str, float]]:
    try:
        import librosa  # type: ignore
        import numpy as np  # type: ignore
    except ImportError as exc:
        raise RuntimeError("librosa and numpy are required for audio feature extraction") from exc

    y, sr = librosa.load(str(audio_path), sr=None, mono=True)
    if y.size == 0:
        return [{"energy": 0.0, "beat": 0.0} for _ in frame_times_ms]

    hop_length = 512
    rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    times = librosa.frames_to_time(range(len(rms)), sr=sr, hop_length=hop_length)
    beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop_length)[1]
    beat_times = set(float(librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop_length)))

    rms_max = float(np.max(rms)) if float(np.max(rms)) > 0 else 1.0
    results: list[dict[str, float]] = []
    for t_ms in frame_times_ms:
        t_sec = t_ms / 1000.0
        idx = int(np.argmin(np.abs(times - t_sec)))
        energy = float(np.clip(rms[idx] / rms_max, 0.0, 1.0))
        beat = 1.0 if any(abs(bt - t_sec) < 0.05 for bt in beat_times) else 0.0
        results.append({"energy": energy, "beat": beat})

    return results
