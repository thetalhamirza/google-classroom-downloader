from unittest.mock import Mock

from googleapiclient.errors import HttpError

from classroom_downloader.retry import execute_with_retry, iter_pages


def http_error(status: int) -> HttpError:
    response = Mock(status=status, reason="error")
    return HttpError(response, b'{"error":{"message":"failed"}}')


def test_retry_retries_rate_limit_then_succeeds():
    request = Mock()
    request.execute.side_effect = [http_error(429), {"ok": True}]
    sleeps = []
    assert execute_with_retry(request, sleeper=sleeps.append, random_fn=lambda: 0) == {"ok": True}
    assert sleeps == [1]


def test_retry_does_not_retry_permission_error():
    request = Mock()
    request.execute.side_effect = http_error(403)
    try:
        execute_with_retry(request, sleeper=lambda _: None)
    except HttpError:
        pass
    else:
        raise AssertionError("403 should propagate")
    assert request.execute.call_count == 1


def test_iter_pages_follows_next_page_token():
    first = Mock()
    first.execute.return_value = {"items": [1], "nextPageToken": "next"}
    second = Mock()
    second.execute.return_value = {"items": [2]}
    resource = Mock()
    resource.list.side_effect = [first, second]
    assert list(iter_pages(resource, "list", "items", pageSize=100)) == [1, 2]
    assert resource.list.call_args_list[1].kwargs["pageToken"] == "next"
