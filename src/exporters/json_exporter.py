from __future__ import annotations

import json
from pathlib import Path

from src.models import Timeline


def export_json(timeline: Timeline, output_path: Path) -> None:
    timeline.validate()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(timeline.to_dict(), ensure_ascii=True, indent=2), encoding="utf-8")
