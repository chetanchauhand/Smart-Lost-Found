import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from database import init_db, seed_demo_data, create_report, list_reports, get_report, update_match_count
from matcher import find_matches

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = os.environ.get("DATABASE_PATH", str(BASE_DIR / "instance" / "lost_found.db"))

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
app.config["DATABASE_PATH"] = DATABASE_PATH

with app.app_context():
    init_db(DATABASE_PATH)
    seed_demo_data(DATABASE_PATH)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "Smart Lost & Found Matcher"})


@app.get("/api/reports")
def reports():
    kind = request.args.get("type", "").strip().lower()
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()
    search = request.args.get("q", "").strip()
    if kind and kind not in {"lost", "found"}:
        return jsonify({"error": "type must be 'lost' or 'found'"}), 400
    rows = list_reports(DATABASE_PATH, kind=kind, category=category,
                        location=location, search=search)
    return jsonify({"reports": rows, "count": len(rows)})


@app.post("/api/reports")
def add_report():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send report details as JSON."}), 400

    required = ["type", "item_name", "category", "location", "description", "reporter_name", "contact"]
    cleaned = {key: str(data.get(key, "")).strip() for key in required}
    missing = [key for key in required if not cleaned[key]]
    if missing:
        return jsonify({"error": "Please complete all required fields.", "fields": missing}), 400
    if cleaned["type"].lower() not in {"lost", "found"}:
        return jsonify({"error": "Choose either Lost or Found."}), 400
    limits = {"item_name": 80, "category": 40, "location": 100, "description": 600,
              "reporter_name": 60, "contact": 120}
    for key, limit in limits.items():
        if len(cleaned[key]) > limit:
            return jsonify({"error": f"{key.replace('_', ' ').title()} must be {limit} characters or fewer."}), 400

    cleaned["type"] = cleaned["type"].lower()
    report_id = create_report(DATABASE_PATH, cleaned)
    new_report = get_report(DATABASE_PATH, report_id)
    opposite = "found" if cleaned["type"] == "lost" else "lost"
    candidates = list_reports(DATABASE_PATH, kind=opposite)
    matches = find_matches(new_report, candidates)
    update_match_count(DATABASE_PATH, report_id, len(matches))
    return jsonify({"message": "Report published.", "report": get_report(DATABASE_PATH, report_id),
                    "matches": matches}), 201


@app.get("/api/reports/<int:report_id>")
def report_detail(report_id):
    report = get_report(DATABASE_PATH, report_id)
    if not report:
        return jsonify({"error": "Report not found."}), 404
    opposite = "found" if report["type"] == "lost" else "lost"
    candidates = list_reports(DATABASE_PATH, kind=opposite)
    return jsonify({"report": report, "matches": find_matches(report, candidates)})


@app.get("/api/stats")
def stats():
    rows = list_reports(DATABASE_PATH)
    lost = sum(1 for row in rows if row["type"] == "lost")
    found = sum(1 for row in rows if row["type"] == "found")
    matched = sum(1 for row in rows if row["match_count"] > 0)
    return jsonify({"total": len(rows), "lost": lost, "found": found, "matched": matched})


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify({"error": error.description}), error.code


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception("Unhandled application error")
    return jsonify({"error": "Something went wrong. Please try again."}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
