from __future__ import annotations

from pathlib import Path


def extract_video_features(video_path: Path, frame_times_ms: list[int]) -> list[dict[str, float]]:
    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
    except ImportError as exc:
        raise RuntimeError("OpenCV and numpy are required for video feature extraction") from exc

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"cannot open video file: {video_path}")

    results: list[dict[str, float]] = []
    try:
        for t_ms in frame_times_ms:
            cap.set(cv2.CAP_PROP_POS_MSEC, float(t_ms))
            ok, frame = cap.read()
            if not ok or frame is None:
                if results:
                    results.append(results[-1].copy())
                else:
                    results.append({"r": 0.0, "g": 0.0, "b": 0.0, "brightness": 0.0, "saturation": 0.0})
                continue

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mean_rgb = rgb.reshape(-1, 3).mean(axis=0)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            mean_hsv = hsv.reshape(-1, 3).mean(axis=0)

            brightness = float(mean_hsv[2] / 255.0)
            saturation = float(mean_hsv[1] / 255.0)
            results.append(
                {
                    "r": float(np.clip(mean_rgb[0], 0, 255)),
                    "g": float(np.clip(mean_rgb[1], 0, 255)),
                    "b": float(np.clip(mean_rgb[2], 0, 255)),
                    "brightness": float(np.clip(brightness, 0.0, 1.0)),
                    "saturation": float(np.clip(saturation, 0.0, 1.0)),
                }
            )
    finally:
        cap.release()

    return results
