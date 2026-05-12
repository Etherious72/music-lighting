from __future__ import annotations

import argparse

from src.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate LED timeline from video and music")
    parser.add_argument("--video", required=True, help="Path to input video file")
    parser.add_argument("--audio", required=True, help="Path to input audio file")
    parser.add_argument("--out", required=True, help="Output directory for timeline files")
    args = parser.parse_args()

    json_path, csv_path = run_pipeline(video_file=args.video, audio_file=args.audio, output_dir=args.out)
    print(f"Generated JSON: {json_path}")
    print(f"Generated CSV : {csv_path}")


if __name__ == "__main__":
    main()
