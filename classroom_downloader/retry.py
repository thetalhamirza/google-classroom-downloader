from __future__ import annotations

import random
import time
from collections.abc import Callable
from typing import Any

from googleapiclient.errors import HttpError

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def execute_with_retry(
    request: Any,
    *,
    attempts: int = 6,
    sleeper: Callable[[float], None] = time.sleep,
    random_fn: Callable[[], float] = random.random,
) -> dict[str, Any]:
    """Execute a Google API request with capped exponential backoff."""
    for attempt in range(attempts):
        try:
            return request.execute()
        except HttpError as exc:
            status = getattr(exc.resp, "status", None)
            if status not in RETRYABLE_STATUS or attempt == attempts - 1:
                raise
            sleeper(min(2**attempt + random_fn(), 32.0))
    raise RuntimeError("unreachable")


def iter_pages(resource: Any, list_method: str, response_key: str, **kwargs: Any):
    """Yield items from a token-paginated Google list endpoint."""
    page_token = None
    while True:
        params = dict(kwargs)
        if page_token:
            params["pageToken"] = page_token
        response = execute_with_retry(getattr(resource, list_method)(**params))
        yield from response.get(response_key, [])
        page_token = response.get("nextPageToken")
        if not page_token:
            break
