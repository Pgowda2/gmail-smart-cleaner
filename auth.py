"""
Google OAuth2 authentication for Gmail, Calendar, and Tasks APIs.
"""

import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import SCOPES, TOKEN_PICKLE, CREDENTIALS_JSON


def get_credentials():
    """Load or create OAuth2 credentials, refreshing if expired."""
    creds = None

    # Load cached token
    if os.path.exists(TOKEN_PICKLE):
        with open(TOKEN_PICKLE, "rb") as f:
            creds = pickle.load(f)

    # Refresh or run interactive flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_JSON):
                raise FileNotFoundError(
                    f"'{CREDENTIALS_JSON}' not found. Download it from the "
                    "Google Cloud Console → APIs & Services → Credentials."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_JSON, SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save for next run
        with open(TOKEN_PICKLE, "wb") as f:
            pickle.dump(creds, f)

    return creds


def build_gmail_service(creds=None):
    """Return an authorised Gmail API service."""
    creds = creds or get_credentials()
    return build("gmail", "v1", credentials=creds)


def build_calendar_service(creds=None):
    """Return an authorised Google Calendar API service."""
    creds = creds or get_credentials()
    return build("calendar", "v3", credentials=creds)


def build_tasks_service(creds=None):
    """Return an authorised Google Tasks API service."""
    creds = creds or get_credentials()
    return build("tasks", "v1", credentials=creds)


def is_authenticated():
    """Quick check — are stored credentials still valid?"""
    try:
        creds = get_credentials()
        return creds is not None and creds.valid
    except Exception:
        return False
