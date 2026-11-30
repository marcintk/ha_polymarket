import logging

import aiohttp
import pytest

from custom_components.polymarket.api import PolymarketApi

URL = "https://example.test/markets"


class FakeResponse:
    def __init__(self, status, payload):
        self.status = status
        self._payload = payload

    async def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


@pytest.fixture
def scripted(monkeypatch):
    queue = []
    instances = []

    class FakeSession:
        def __init__(self):
            self.calls = []
            instances.append(self)

        def get(self, url, headers=None):
            self.calls.append((url, headers))
            item = queue.pop(0)
            if isinstance(item, Exception):
                raise item
            return item

    monkeypatch.setattr(aiohttp, "ClientSession", FakeSession)
    return queue, instances


def _warnings(caplog):
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]


async def test_counters_start_at_zero_and_no_session_created(scripted):
    _, instances = scripted
    api = PolymarketApi()

    assert api.query_count() == 0
    assert api.query_failed() == 0
    assert instances == []


async def test_success_creates_session_and_returns_json(scripted):
    queue, instances = scripted
    queue.append(FakeResponse(200, {"a": 1}))
    api = PolymarketApi()

    result = await api.async_get_json(URL)

    assert result == {"a": 1}
    assert len(instances) == 1
    url, headers = instances[0].calls[0]
    assert url == URL
    assert headers["Accept"] == "application/ld+json"
    assert "User-Agent" in headers
    assert api.query_count() == 1
    assert api.query_failed() == 0


async def test_session_reused_across_calls(scripted):
    queue, instances = scripted
    queue.extend([FakeResponse(200, {"n": 1}), FakeResponse(200, {"n": 2})])
    api = PolymarketApi()

    first = await api.async_get_json(URL)
    second = await api.async_get_json(URL)

    assert first == {"n": 1}
    assert second == {"n": 2}
    assert len(instances) == 1
    assert len(instances[0].calls) == 2
    assert api.query_count() == 2
    assert api.query_failed() == 0


async def test_non_200_logs_warning_and_returns_none(scripted, caplog):
    queue, _ = scripted
    queue.append(FakeResponse(404, {"error": "nope"}))
    api = PolymarketApi()

    with caplog.at_level(logging.WARNING):
        result = await api.async_get_json(URL)

    assert result is None
    assert api.query_count() == 1
    assert api.query_failed() == 0
    messages = _warnings(caplog)
    assert len(messages) == 1
    assert "404" in messages[0]
    assert URL in messages[0]
    assert "nope" in messages[0]


async def test_exception_returns_none_counts_failure_and_resets_session(
    scripted, caplog
):
    queue, instances = scripted
    queue.extend([ValueError("boom"), FakeResponse(200, {"ok": True})])
    api = PolymarketApi()

    with caplog.at_level(logging.WARNING):
        failed = await api.async_get_json(URL)
        recovered = await api.async_get_json(URL)

    assert failed is None
    assert recovered == {"ok": True}
    assert api.query_count() == 2
    assert api.query_failed() == 1
    assert len(instances) == 2
    assert any("API call failed" in m and "boom" in m for m in _warnings(caplog))


async def test_json_parse_error_is_counted_as_failure(scripted, caplog):
    queue, _ = scripted
    queue.append(FakeResponse(200, ValueError("bad json")))
    api = PolymarketApi()

    with caplog.at_level(logging.WARNING):
        result = await api.async_get_json(URL)

    assert result is None
    assert api.query_count() == 1
    assert api.query_failed() == 1
    assert any("bad json" in m for m in _warnings(caplog))


def _messages(caplog, level):
    return [r.getMessage() for r in caplog.records if r.levelno == level]


async def test_debug_logs_exact_messages(scripted, caplog):
    queue, _ = scripted
    queue.append(FakeResponse(200, {"a": 1}))
    api = PolymarketApi()

    with caplog.at_level(logging.DEBUG):
        await api.async_get_json(URL)

    assert _messages(caplog, logging.DEBUG) == [
        f"Calling API: '{URL}'...",
        f"Awaitng API response from {URL}...",
    ]


async def test_non_200_exact_warning_message(scripted, caplog):
    queue, _ = scripted
    queue.append(FakeResponse(500, {"error": "x"}))
    api = PolymarketApi()

    with caplog.at_level(logging.WARNING):
        await api.async_get_json(URL)

    assert _warnings(caplog) == [
        f"Received status 500 for {URL}, result={{'error': 'x'}}"
    ]


async def test_failure_exact_message_and_cumulative_count(scripted, caplog):
    queue, _ = scripted
    queue.extend([ValueError("boom"), ValueError("bang")])
    api = PolymarketApi()

    with caplog.at_level(logging.WARNING):
        await api.async_get_json(URL)
        await api.async_get_json(URL)

    assert api.query_failed() == 2
    assert api.query_count() == 2
    assert _warnings(caplog) == ["API call failed: boom", "API call failed: bang"]
