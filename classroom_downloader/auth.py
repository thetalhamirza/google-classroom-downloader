from __future__ import annotations

import json
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from oauthlib.oauth2 import OAuth2Error

from .constants import SCOPES
from .paths import default_token_path, write_private_text


class AuthenticationError(RuntimeError):
    pass


# Google currently treats these two read-only scopes as aliases and can return
# the latter when the former was requested. oauthlib otherwise rejects the
# standards-compliant token response before google-auth can store it.
_COURSEWORK_SCOPE = "https://www.googleapis.com/auth/classroom.coursework.me.readonly"
_SUBMISSIONS_SCOPE = (
    "https://www.googleapis.com/auth/classroom.student-submissions.me.readonly"
)


def authenticate(client_secrets: Path, token_path: Path | None = None) -> Credentials:
    """Load, refresh, or interactively create desktop OAuth credentials."""
    token_path = token_path or default_token_path()
    credentials: Credentials | None = None

    if token_path.exists():
        try:
            # Load the scopes recorded in the token. Passing SCOPES here would
            # incorrectly make an old token appear to include newly added scopes.
            credentials = Credentials.from_authorized_user_file(str(token_path))
        except (ValueError, json.JSONDecodeError, OSError):
            credentials = None

    if credentials and not _credentials_have_required_scopes(credentials):
        credentials = None

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
        except GoogleAuthError:
            credentials = None

    if not credentials or not credentials.valid:
        if not client_secrets.is_file():
            raise AuthenticationError(
                f"OAuth client file not found: {client_secrets}. "
                "Download a Desktop app client JSON from Google Cloud Console."
            )
        try:
            flow = InstalledAppFlow.from_client_secrets_file(str(client_secrets), SCOPES)
            with _allow_scope_alias_response():
                credentials = flow.run_local_server(
                    host="localhost", port=0, open_browser=True, prompt="consent"
                )
            _validate_granted_scopes(credentials)
        except (GoogleAuthError, OAuth2Error, ValueError, OSError) as exc:
            raise AuthenticationError(f"OAuth authentication failed: {exc}") from exc

    write_private_text(token_path, credentials.to_json())
    return credentials


@contextmanager
def _allow_scope_alias_response() -> Iterator[None]:
    """Let the flow finish so the returned scopes can be validated explicitly."""
    name = "OAUTHLIB_RELAX_TOKEN_SCOPE"
    previous = os.environ.get(name)
    os.environ[name] = "1"
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = previous


def _validate_granted_scopes(credentials: Credentials) -> None:
    granted = credentials.granted_scopes
    if not granted:
        return
    granted_set = set(granted)
    missing = []
    for required in SCOPES:
        if required in granted_set:
            continue
        if required == _COURSEWORK_SCOPE and _SUBMISSIONS_SCOPE in granted_set:
            continue
        missing.append(required)
    if missing:
        raise AuthenticationError(
            "Google did not grant all required read-only permissions: "
            + ", ".join(missing)
        )


def _credentials_have_required_scopes(credentials: Credentials) -> bool:
    available = set(credentials.scopes or ()) | set(credentials.granted_scopes or ())
    for required in SCOPES:
        if required in available:
            continue
        if required == _COURSEWORK_SCOPE and _SUBMISSIONS_SCOPE in available:
            continue
        return False
    return True
