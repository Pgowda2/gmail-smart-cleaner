"""
Configuration and constants for Gmail Smart Cleaner.
"""

import os

# ─── Default Settings ────────────────────────────────────────────────
DEFAULT_DAYS_THRESHOLD = 15
BATCH_SIZE = 1000
MAX_BODY_CHARS = 800

# ─── Google OAuth Scopes ─────────────────────────────────────────────
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/tasks",
]

# ─── File Paths ──────────────────────────────────────────────────────
TOKEN_PICKLE = "token.pickle"
CREDENTIALS_JSON = "credentials.json"

# ─── Anthropic API ───────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-6"

# ─── Classification Keywords ────────────────────────────────────────
KEYWORDS = {
    "meeting": [
        "zoom", "google meet", "teams", "meeting invite", "standup",
        "video call", "conference call", "sync", "scrum", "daily standup",
        "weekly sync", "team meeting", "calendar invite",
    ],
    "event": [
        "webinar", "rsvp", "invitation", "hackathon", "seminar",
        "workshop", "summit", "conference", "tech talk", "meetup",
        "registration", "event registration",
    ],
    "job": [
        "interview", "offer letter", "shortlisted", "application received",
        "joining date", "onboarding", "recruitment", "hiring",
        "congratulations", "job application", "position", "resume",
        "cover letter", "job offer", "selection", "candidature",
    ],
}

# ─── Category → Action Mapping ──────────────────────────────────────
CATEGORY_ACTIONS = {
    "meeting": {"should_calendar": True, "should_task": False},
    "event":   {"should_calendar": True, "should_task": False},
    "job":     {"should_calendar": False, "should_task": True},
}
