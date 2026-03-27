from __future__ import annotations

from flask import Flask, jsonify, request
from flask_cors import CORS

from resume_parser import extract_text_from_file
from scorer import analyze_resume


app = Flask(__name__)
CORS(app)


@app.get("/api/health")
def health_check():
    return jsonify({"status": "ok"})


@app.post("/api/analyze")
def analyze():
    uploaded_file = request.files.get("resume")

    if uploaded_file is None or not uploaded_file.filename:
        return jsonify({"error": "Resume file is required."}), 400

    try:
        resume_text = extract_text_from_file(uploaded_file)
        if not resume_text:
            return jsonify({"error": "No readable text found in the uploaded resume."}), 400

        result = analyze_resume(resume_text)
        result["resume_preview"] = resume_text[:700]
        result["extracted_text"] = resume_text
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Unexpected server error: {exc}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
