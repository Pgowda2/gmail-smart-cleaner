"""
Google Calendar API client — create events for important emails.
"""

from datetime import datetime, timedelta

from dateutil import parser as dateutil_parser


def create_event(service, email: dict, classification: dict):
    """
    Insert an event into the user's primary Google Calendar.
    Returns the created event dict or None on failure.
    """
    try:
        start_dt = _resolve_start_time(classification.get("event_time"))
        end_dt = start_dt + timedelta(hours=1)

        event_body = {
            "summary": email.get("subject", "(no subject)"),
            "description": (
                f"From: {email.get('from', 'unknown')}\n\n"
                f"Summary: {classification.get('summary', '')}\n\n"
                f"Category: {classification.get('category', 'unknown')}\n"
                f"— Auto-created by Gmail Smart Cleaner"
            ),
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": "UTC",
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": "UTC",
            },
            "reminders": {
                "useDefault": False,
                "overrides": [
                    {"method": "popup", "minutes": 30},
                ],
            },
        }

        created = (
            service.events()
            .insert(calendarId="primary", body=event_body)
            .execute()
        )
        return created

    except Exception as e:
        return None


def _resolve_start_time(event_time_str: str | None) -> datetime:
    """
    Parse an ISO time string, or fall back to tomorrow at 09:00 UTC.
    """
    if event_time_str:
        try:
            return dateutil_parser.parse(event_time_str)
        except (ValueError, TypeError):
            pass

    tomorrow = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    tomorrow += timedelta(days=1)
    return tomorrow
