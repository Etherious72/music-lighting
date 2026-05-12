from __future__ import annotations

from pathlib import Path

from src.models import Timeline


def export_csv(timeline: Timeline, output_path: Path) -> None:
    timeline.validate()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = ["t_ms,r,g,b,brightness,mode,energy"]
    for frame in timeline.frames:
        lines.append(
            f"{frame.t_ms},{frame.r},{frame.g},{frame.b},{frame.brightness:.6f},{frame.mode},{frame.energy:.6f}"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
