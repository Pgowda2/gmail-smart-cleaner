"""
Gmail API client — scan, parse, trash, and purge emails.
"""

import base64
from datetime import datetime, timedelta

from config import BATCH_SIZE


def get_old_emails(service, days=15):
    """
    Fetch all messages older than `days` from the user's mailbox.
    Returns a list of dicts: {id, subject, from, date, body, labels, is_starred}.
    """
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y/%m/%d")
    query = f"before:{cutoff}"

    message_stubs = []
    page_token = None

    while True:
        resp = (
            service.users()
            .messages()
            .list(userId="me", q=query, pageToken=page_token, maxResults=500)
            .execute()
        )
        message_stubs.extend(resp.get("messages", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            break

    emails = []
    for stub in message_stubs:
        msg = _fetch_full_message(service, stub["id"])
        if msg:
            emails.append(msg)

    return emails


def _fetch_full_message(service, msg_id):
    """Fetch a single message and parse its headers + body."""
    try:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=msg_id, format="full")
            .execute()
        )

        headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
        labels = msg.get("labelIds", [])

        return {
            "id": msg["id"],
            "subject": headers.get("subject", "(no subject)"),
            "from": headers.get("from", "unknown"),
            "date": headers.get("date", ""),
            "body": _extract_body(msg["payload"]),
            "labels": labels,
            "is_starred": "STARRED" in labels,
        }
    except Exception:
        return None


def _extract_body(payload):
    """Extract plain-text body from MIME payload (recursive)."""
    # Direct body on the payload
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return _decode(payload["body"]["data"])

    # Walk parts tree
    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return _decode(part["body"]["data"])
        # Nested multipart
        if part.get("parts"):
            result = _extract_body(part)
            if result:
                return result

    return ""


def _decode(data):
    """Base64url → UTF-8 string."""
    return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")


def trash_emails(service, message_ids):
    """Move emails to Trash via batchModify (batches of BATCH_SIZE)."""
    trashed = 0
    for i in range(0, len(message_ids), BATCH_SIZE):
        batch = message_ids[i : i + BATCH_SIZE]
        service.users().messages().batchModify(
            userId="me",
            body={
                "ids": batch,
                "addLabelIds": ["TRASH"],
                "removeLabelIds": ["INBOX", "UNREAD"],
            },
        ).execute()
        trashed += len(batch)
    return trashed


def purge_spam(service):
    """Permanently delete every message in the SPAM folder."""
    message_stubs = []
    page_token = None

    while True:
        resp = (
            service.users()
            .messages()
            .list(userId="me", labelIds=["SPAM"], pageToken=page_token, maxResults=500)
            .execute()
        )
        message_stubs.extend(resp.get("messages", []))
        page_token = resp.get("nextPageToken")
        if not page_token:
            break

    if not message_stubs:
        return 0

    ids = [m["id"] for m in message_stubs]
    for i in range(0, len(ids), BATCH_SIZE):
        batch = ids[i : i + BATCH_SIZE]
        service.users().messages().batchDelete(
            userId="me", body={"ids": batch}
        ).execute()

    return len(ids)
