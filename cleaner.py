"""
Cleaner orchestrator — ties together Gmail scan, classification,
Calendar/Task creation, and email deletion.
"""

from datetime import datetime

from auth import build_gmail_service, build_calendar_service, build_tasks_service
from gmail_client import get_old_emails, trash_emails, purge_spam
from classifier import classify
from calendar_client import create_event
from tasks_client import create_task
from config import DEFAULT_DAYS_THRESHOLD


# In-memory stats from the last run
_last_stats: dict | None = None


def run(days: int | None = None) -> dict:
    """
    Execute the full cleaning pipeline and return a stats dict.

    1. Purge all spam.
    2. Scan emails older than `days`.
    3. Classify each email.
    4. Save important emails to Calendar / Tasks.
    5. Trash unimportant, non-starred emails.
    """
    global _last_stats

    days = days or DEFAULT_DAYS_THRESHOLD
    errors: list[str] = []
    important_emails: list[dict] = []

    # ── Build API services ───────────────────────────────────────────
    try:
        creds = None
        from auth import get_credentials
        creds = get_credentials()
    except Exception as e:
        return _error_stats(f"Authentication failed: {e}")

    gmail = build_gmail_service(creds)
    calendar = build_calendar_service(creds)
    tasks = build_tasks_service(creds)

    # ── Step 1: Purge spam ───────────────────────────────────────────
    try:
        spam_deleted = purge_spam(gmail)
    except Exception as e:
        spam_deleted = 0
        errors.append(f"Spam purge failed: {e}")

    # ── Step 2: Scan old emails ──────────────────────────────────────
    try:
        emails = get_old_emails(gmail, days=days)
    except Exception as e:
        return _error_stats(f"Gmail scan failed: {e}")

    emails_scanned = len(emails)
    emails_to_trash: list[str] = []
    events_added = 0
    tasks_added = 0

    # ── Step 3–4: Classify and act ───────────────────────────────────
    for email in emails:
        # Protection rule: never touch starred emails
        if email.get("is_starred"):
            continue

        result = classify(email)

        if result["is_important"]:
            saved_to_parts: list[str] = []

            # Save to Calendar
            if result["should_calendar"]:
                event = create_event(calendar, email, result)
                if event:
                    events_added += 1
                    saved_to_parts.append("Calendar")
                else:
                    errors.append(f"Calendar event failed for: {email['subject']}")

            # Save to Tasks
            if result["should_task"]:
                task = create_task(tasks, email, result)
                if task:
                    tasks_added += 1
                    saved_to_parts.append("Tasks")
                else:
                    errors.append(f"Task creation failed for: {email['subject']}")

            important_emails.append({
                "subject": email.get("subject", ""),
                "from": email.get("from", ""),
                "category": result["category"],
                "saved_to": ", ".join(saved_to_parts) if saved_to_parts else "None",
            })
        else:
            # Not important → mark for deletion
            emails_to_trash.append(email["id"])

    # ── Step 5: Trash unimportant emails ─────────────────────────────
    emails_deleted = 0
    if emails_to_trash:
        try:
            emails_deleted = trash_emails(gmail, emails_to_trash)
        except Exception as e:
            errors.append(f"Trash operation failed: {e}")

    # ── Build stats ──────────────────────────────────────────────────
    stats = {
        "emails_scanned": emails_scanned,
        "emails_deleted": emails_deleted,
        "spam_deleted": spam_deleted,
        "events_added": events_added,
        "tasks_added": tasks_added,
        "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "important_emails": important_emails,
        "errors": errors,
    }

    _last_stats = stats
    return stats


def get_last_stats() -> dict | None:
    """Return stats from the most recent run, or None."""
    return _last_stats


def _error_stats(message: str) -> dict:
    """Return a stats dict representing a fatal error."""
    return {
        "emails_scanned": 0,
        "emails_deleted": 0,
        "spam_deleted": 0,
        "events_added": 0,
        "tasks_added": 0,
        "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "important_emails": [],
        "errors": [message],
    }
