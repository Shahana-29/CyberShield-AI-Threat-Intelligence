import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from detection.analyzer import analyze_content
from database import init_db, save_scan, get_scans, delete_scan
from integrations.dify import ask_dify

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
init_db()

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/analyze")
def api_analyze():
    payload = request.get_json(silent=True) or {}
    content = str(payload.get("content", "")).strip()
    scan_type = str(payload.get("scan_type", "message")).lower()
    if not content:
        return jsonify({"error": "Enter an email, message, or URL to analyze."}), 400
    if len(content) > 12000:
        return jsonify({"error": "Input is too long (maximum 12,000 characters)."}), 400
    if scan_type not in {"message", "email", "url"}:
        return jsonify({"error": "Unsupported scan type."}), 400

    result = analyze_content(content, scan_type)
    scan_id = save_scan(scan_type, content, result)
    result["scan_id"] = scan_id
    return jsonify(result)

@app.get("/api/history")
def api_history():
    return jsonify({"scans": get_scans()})

@app.delete("/api/history/<int:scan_id>")
def api_delete_history(scan_id):
    if delete_scan(scan_id):
        return jsonify({"deleted": True})
    return jsonify({"error": "Scan not found."}), 404

@app.post("/api/assistant")
def api_assistant():
    payload = request.get_json(silent=True) or {}
    question = str(payload.get("question", "")).strip()
    if not question:
        return jsonify({"error": "Enter a question."}), 400
    if len(question) > 4000:
        return jsonify({"error": "Question is too long."}), 400
    answer = ask_dify(question)
    return jsonify({"answer": answer})

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": "Request is too large."}), 413

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
