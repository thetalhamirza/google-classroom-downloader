import os
from types import SimpleNamespace

import pytest

from classroom_downloader.auth import (
    AuthenticationError,
    _allow_scope_alias_response,
    _credentials_have_required_scopes,
    _validate_granted_scopes,
)
from classroom_downloader.constants import SCOPES


def test_google_coursework_scope_alias_is_accepted():
    granted = [
        scope
        for scope in SCOPES
        if scope != "https://www.googleapis.com/auth/classroom.coursework.me.readonly"
    ]
    granted.append(
        "https://www.googleapis.com/auth/classroom.student-submissions.me.readonly"
    )
    _validate_granted_scopes(SimpleNamespace(granted_scopes=granted))


def test_unrelated_missing_scope_is_rejected():
    with pytest.raises(AuthenticationError):
        _validate_granted_scopes(SimpleNamespace(granted_scopes=SCOPES[:-1]))


def test_relaxed_scope_environment_is_restored(monkeypatch):
    monkeypatch.delenv("OAUTHLIB_RELAX_TOKEN_SCOPE", raising=False)
    with _allow_scope_alias_response():
        assert os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] == "1"
    assert "OAUTHLIB_RELAX_TOKEN_SCOPE" not in os.environ


def test_old_token_missing_new_topic_scope_requires_authorization():
    old_scopes = [
        scope
        for scope in SCOPES
        if scope != "https://www.googleapis.com/auth/classroom.topics.readonly"
    ]
    credentials = SimpleNamespace(scopes=old_scopes, granted_scopes=None)
    assert not _credentials_have_required_scopes(credentials)


def test_current_token_has_every_required_scope():
    credentials = SimpleNamespace(scopes=SCOPES, granted_scopes=None)
    assert _credentials_have_required_scopes(credentials)
