from __future__ import annotations


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def fuse_frame(
    video_feature: dict[str, float],
    audio_feature: dict[str, float],
    video_weight: float,
    audio_weight: float,
    mode: str,
) -> dict[str, float]:
    energy = clamp(audio_feature.get("energy", 0.0), 0.0, 1.0)
    beat = clamp(audio_feature.get("beat", 0.0), 0.0, 1.0)

    r = video_feature.get("r", 0.0)
    g = video_feature.get("g", 0.0)
    b = video_feature.get("b", 0.0)
    base_brightness = clamp(video_feature.get("brightness", 0.0), 0.0, 1.0)

    if mode == "calm":
        energy_gain = 0.12
        beat_gain = 0.04
    elif mode == "groove":
        energy_gain = 0.2
        beat_gain = 0.1
    else:
        energy_gain = 0.32
        beat_gain = 0.18

    audio_boost = clamp(energy * energy_gain + beat * beat_gain, 0.0, 0.4)
    target_brightness = clamp(
        video_weight * base_brightness + audio_weight * clamp(base_brightness + audio_boost, 0.0, 1.0),
        0.0,
        1.0,
    )

    sat_boost = audio_weight * (0.08 + 0.12 * energy)
    gray = (r + g + b) / 3.0
    r2 = clamp(gray + (r - gray) * (1.0 + sat_boost), 0.0, 255.0)
    g2 = clamp(gray + (g - gray) * (1.0 + sat_boost), 0.0, 255.0)
    b2 = clamp(gray + (b - gray) * (1.0 + sat_boost), 0.0, 255.0)

    return {"r": r2, "g": g2, "b": b2, "brightness": target_brightness, "energy": energy}
