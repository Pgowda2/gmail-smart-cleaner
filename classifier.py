"""
Email classifier — Claude AI with keyword-matching fallback.
"""

import json
import re
from datetime import datetime, timedelta

from dateutil import parser as dateutil_parser

from config import (
    ANTHROPIC_API_KEY,
    CLAUDE_MODEL,
    CATEGORY_ACTIONS,
    KEYWORDS,
    MAX_BODY_CHARS,
)


def classify(email: dict) -> dict:
    """
    Classify an email and return:
      {is_important, category, should_calendar, should_task, summary, event_time}
    """
    # Try keyword matching first (fast path)
    kw_result = _keyword_classify(email)
    if kw_result["is_important"]:
        return kw_result

    # Try Claude API if a key is configured
    if ANTHROPIC_API_KEY:
        ai_result = _claude_classify(email)
        if ai_result:
            return ai_result

    # Fallback to keyword result (not important)
    return kw_result


# ─── Keyword Matching ────────────────────────────────────────────────

def _keyword_classify(email: dict) -> dict:
    """Check subject + body against keyword lists."""
    text = (
        (email.get("subject", "") + " " + email.get("body", "")[:MAX_BODY_CHARS])
        .lower()
    )

    for category, words in KEYWORDS.items():
        for word in words:
            if word in text:
                actions = CATEGORY_ACTIONS.get(category, {})
                return {
                    "is_important": True,
                    "category": category,
                    "should_calendar": actions.get("should_calendar", False),
                    "should_task": actions.get("should_task", False),
                    "summary": _quick_summary(email),
                    "event_time": _extract_time(email),
                }

    return _not_important()


# ─── Claude AI Classification ───────────────────────────────────────

def _claude_classify(email: dict) -> dict | None:
    """Send email to Claude for classification. Returns dict or None."""
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        prompt = f"""Classify this email into one of four categories.

Categories:
- "meeting"  — zoom calls, google meet, standup, video calls, conference calls
- "event"    — webinars, hackathons, seminars, workshops, summits, invitations
- "job"      — interviews, offer letters, onboarding, recruitment, hiring
- "none"     — everything else (newsletters, promos, receipts, social, etc.)

Email subject: {email.get("subject", "")}
Email from: {email.get("from", "")}
Email body (first 800 chars):
{email.get("body", "")[:MAX_BODY_CHARS]}

Respond with ONLY a JSON object (no markdown, no explanation):
{{
  "is_important": true/false,
  "category": "meeting" | "event" | "job" | "none",
  "summary": "one-line summary of the email",
  "event_time": "ISO 8601 datetime string or null"
}}"""

        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text.strip()
        # Strip possible markdown fences
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        data = json.loads(raw)

        category = data.get("category", "none")
        is_important = data.get("is_important", False) and category != "none"
        actions = CATEGORY_ACTIONS.get(category, {})

        event_time = None
        if data.get("event_time"):
            try:
                event_time = dateutil_parser.parse(data["event_time"]).isoformat()
            except (ValueError, TypeError):
                event_time = None

        return {
            "is_important": is_important,
            "category": category if is_important else "none",
            "should_calendar": actions.get("should_calendar", False) if is_important else False,
            "should_task": actions.get("should_task", False) if is_important else False,
            "summary": data.get("summary", _quick_summary(email)),
            "event_time": event_time,
        }

    except Exception:
        return None


# ─── Helpers ─────────────────────────────────────────────────────────

def _quick_summary(email: dict) -> str:
    """Build a short summary from subject + sender."""
    subject = email.get("subject", "(no subject)")
    sender = email.get("from", "unknown")
    return f"{subject} — from {sender}"


def _extract_time(email: dict) -> str | None:
    """Try to pull a datetime from the email body; return ISO string or None."""
    text = email.get("body", "")[:MAX_BODY_CHARS]
    # Common datetime patterns
    patterns = [
        r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}",              # 2025-06-20T14:00
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\s+\d{1,2}:\d{2}", # 06/20/2025 14:00
        r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,?\s+\w+\s+\d{1,2},?\s+\d{4}\s+(?:at\s+)?\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?",
        r"\w+\s+\d{1,2},?\s+\d{4}\s+(?:at\s+)?\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?",
    ]

    for pat in patterns:
        match = re.search(pat, text)
        if match:
            try:
                dt = dateutil_parser.parse(match.group(), fuzzy=True)
                return dt.isoformat()
            except (ValueError, TypeError):
                continue

    return None


def _not_important() -> dict:
    """Default 'not important' result."""
    return {
        "is_important": False,
        "category": "none",
        "should_calendar": False,
        "should_task": False,
        "summary": "",
        "event_time": None,
    }
