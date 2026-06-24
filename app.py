"""
Flask application — serves the dashboard and exposes API endpoints.
"""

from flask import Flask, render_template, request, jsonify

import cleaner
from auth import is_authenticated, build_tasks_service, get_credentials
from tasks_client import get_all_tasks
from config import DEFAULT_DAYS_THRESHOLD

app = Flask(__name__)


# ─── Pages ───────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the dashboard UI."""
    return render_template("index.html")


# ─── API Endpoints ───────────────────────────────────────────────────

@app.route("/api/run", methods=["POST"])
def api_run():
    """
    Run the cleaner pipeline.
    Accepts JSON body: {"days": 15}
    Returns stats JSON.
    """
    data = request.get_json(silent=True) or {}
    days = data.get("days", DEFAULT_DAYS_THRESHOLD)

    try:
        days = int(days)
    except (TypeError, ValueError):
        days = DEFAULT_DAYS_THRESHOLD

    stats = cleaner.run(days=days)
    return jsonify(stats)


@app.route("/api/tasks", methods=["GET"])
def api_tasks():
    """Return all tasks from the user's default Google Tasks list."""
    try:
        creds = get_credentials()
        service = build_tasks_service(creds)
        tasks = get_all_tasks(service)
        return jsonify({"tasks": tasks})
    except Exception as e:
        return jsonify({"tasks": [], "error": str(e)}), 500


@app.route("/api/stats", methods=["GET"])
def api_stats():
    """Return stats from the last cleaner run."""
    stats = cleaner.get_last_stats()
    if stats:
        return jsonify(stats)
    return jsonify({"message": "No run yet. Click 'Run Now' to start."}), 200


@app.route("/api/auth", methods=["GET"])
def api_auth():
    """Check whether stored credentials are valid."""
    authed = is_authenticated()
    return jsonify({"authenticated": authed})


# ─── Entry Point ─────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
