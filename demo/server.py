#!/usr/bin/env python3
"""Local demo server — mirrors the Lambda API without AWS."""

import json
import os
import sys
import time
import uuid
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# Add shared layer to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend" / "layer" / "python"))

from scoring import analyze_resume
from parsing import extract_text

app = Flask(__name__)
CORS(app)

STORAGE = Path(__file__).resolve().parent / "storage"
STORAGE.mkdir(exist_ok=True)
HISTORY_FILE = STORAGE / "history.json"


def load_history() -> list:
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text())
    return []


def save_history(items: list):
    HISTORY_FILE.write_text(json.dumps(items, indent=2))


@app.route("/upload", methods=["POST"])
def upload():
    body = request.get_json(silent=True) or {}
    filename = body.get("filename", "resume.pdf")
    content_type = body.get("content_type", "application/pdf")

    analysis_id = str(uuid.uuid4())
    ext = filename.rsplit(".", 1)[-1] if "." in filename else "pdf"
    s3_key = f"uploads/{analysis_id}.{ext}"

    return jsonify({
        "analysis_id": analysis_id,
        "upload_url": f"http://localhost:5000/files/{analysis_id}?ext={ext}",
        "s3_key": s3_key,
        "expires_in": 300,
        "_demo": True,
    })


@app.route("/files/<analysis_id>", methods=["PUT"])
def receive_file(analysis_id):
    ext = request.args.get("ext", "pdf")
    filepath = STORAGE / f"{analysis_id}.{ext}"
    filepath.write_bytes(request.get_data())
    return jsonify({"ok": True, "analysis_id": analysis_id})


@app.route("/analyze", methods=["POST"])
def analyze():
    body = request.get_json(silent=True) or {}
    analysis_id = body.get("analysis_id")
    s3_key = body.get("s3_key", "")
    job_description = body.get("job_description", "")
    filename = body.get("filename", "resume.pdf")

    if not analysis_id or not job_description.strip():
        return jsonify({"error": "analysis_id and job_description are required"}), 400

    ext = s3_key.rsplit(".", 1)[-1] if "." in s3_key else "pdf"
    filepath = STORAGE / f"{analysis_id}.{ext}"
    if not filepath.exists():
        return jsonify({"error": "Resume file not found. Upload first."}), 404

    file_data = filepath.read_bytes()
    content_type = body.get("content_type", "application/pdf")

    try:
        resume_text = extract_text(file_data, content_type, filename)
    except ValueError as e:
        return jsonify({"error": str(e)}), 422

    if len(resume_text.strip()) < 20:
        return jsonify({"error": "Could not extract meaningful text from resume"}), 422

    result = analyze_resume(resume_text, job_description)
    timestamp = int(time.time())

    record = {
        "analysis_id": analysis_id,
        "timestamp": timestamp,
        "filename": filename,
        "s3_key": s3_key,
        "job_description_preview": job_description[:200],
        "overall_score": result["overall_score"],
        "verdict": result["verdict"],
        "result": result,
    }

    history = load_history()
    history = [h for h in history if h["analysis_id"] != analysis_id]
    history.insert(0, record)
    save_history(history[:50])

    return jsonify({"analysis_id": analysis_id, "timestamp": timestamp, **result})


@app.route("/history", methods=["GET"])
def history():
    analysis_id = request.args.get("analysis_id")
    items = load_history()

    if analysis_id:
        match = next((i for i in items if i["analysis_id"] == analysis_id), None)
        if not match:
            return jsonify({"error": "Analysis not found"}), 404
        return jsonify(match)

    summaries = [
        {
            "analysis_id": i["analysis_id"],
            "timestamp": i.get("timestamp"),
            "filename": i.get("filename"),
            "overall_score": i.get("overall_score"),
            "verdict": i.get("verdict"),
        }
        for i in items
    ]
    return jsonify({"history": summaries})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "mode": "demo"})


@app.route("/")
def index():
    return send_from_directory(ROOT / "frontend", "index.html")


@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory(ROOT / "frontend", filename)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"ATS Demo Server running at http://localhost:{port}")
    print("Open in browser to use the UI, or hit /health to verify.")
    app.run(host="0.0.0.0", port=port, debug=True)
