from __future__ import annotations

import json
import secrets
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename

from src.config import PipelineConfig
from src.exporters.csv_exporter import export_csv
from src.exporters.json_exporter import export_json
from src.pipeline import generate_timeline


BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
RUN_DIR = BASE_DIR / "runs"
UPLOAD_DIR = RUN_DIR / "uploads"
OUTPUT_DIR = RUN_DIR / "outputs"

for p in (UPLOAD_DIR, OUTPUT_DIR):
    p.mkdir(parents=True, exist_ok=True)


def create_app() -> Flask:
    app = Flask(__name__, template_folder=str(WEB_DIR / "templates"), static_folder=str(WEB_DIR / "static"))

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.post("/api/generate")
    def generate():
        video = request.files.get("video")
        audio = request.files.get("audio")
        if video is None or audio is None:
            return jsonify({"error": "video and audio are required"}), 400

        run_id = secrets.token_hex(8)
        run_upload = UPLOAD_DIR / run_id
        run_output = OUTPUT_DIR / run_id
        run_upload.mkdir(parents=True, exist_ok=True)
        run_output.mkdir(parents=True, exist_ok=True)

        video_name = secure_filename(video.filename or "video.mp4")
        audio_name = secure_filename(audio.filename or "audio.mp3")
        video_path = run_upload / video_name
        audio_path = run_upload / audio_name
        video.save(video_path)
        audio.save(audio_path)

        (run_output / "manifest.json").write_text(
            '{"video_name": "%s", "audio_name": "%s"}' % (video_name, audio_name),
            encoding="utf-8",
        )

        timeline = generate_timeline(str(video_path), str(audio_path), config=PipelineConfig())

        json_path = run_output / "timeline.json"
        csv_path = run_output / "timeline.csv"
        export_json(timeline, json_path)
        export_csv(timeline, csv_path)

        payload = timeline.to_dict()
        return jsonify(
            {
                "run_id": run_id,
                "timeline": payload,
                "video_url": f"/api/media/{run_id}/video",
                "json_url": f"/api/export/{run_id}/json",
                "csv_url": f"/api/export/{run_id}/csv",
            }
        )

    @app.get("/api/media/<run_id>/video")
    def media_video(run_id: str):
        run_upload = UPLOAD_DIR / run_id
        run_output = OUTPUT_DIR / run_id
        if not run_upload.exists() or not run_output.exists():
            return jsonify({"error": "run not found"}), 404

        manifest = run_output / "manifest.json"
        if not manifest.exists():
            return jsonify({"error": "video not found"}), 404
        data = json.loads(manifest.read_text(encoding="utf-8"))
        video = run_upload / data["video_name"]
        if not video.exists():
            return jsonify({"error": "video not found"}), 404
        return send_file(video)

    @app.get("/api/export/<run_id>/<fmt>")
    def export(run_id: str, fmt: str):
        run_output = OUTPUT_DIR / run_id
        if fmt == "json":
            path = run_output / "timeline.json"
            mime = "application/json"
        elif fmt == "csv":
            path = run_output / "timeline.csv"
            mime = "text/csv"
        else:
            return jsonify({"error": "unsupported format"}), 400

        if not path.exists():
            return jsonify({"error": "file not found"}), 404
        return send_file(path, mimetype=mime, as_attachment=True)

    return app


def main() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=8000, debug=True)


if __name__ == "__main__":
    main()
