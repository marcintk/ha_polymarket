import json
import logging
from datetime import datetime

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import frame

from custom_components.polymarket.coordinator import (
    EventData,
    EventsData,
    MarketData,
    PolyMarketDataUpdateCoordinator,
)
from custom_components.polymarket.api import PolymarketApi
from custom_components.polymarket.query import PolyMarketQuery

HEAD = "http://gamma-api.polymarket.com/events?ascending=false&order=volume24hr&active=true&closed=false"


class FakeApi:
    def __init__(self, payloads):
        self.payloads = list(payloads)
        self.urls = []
        self.count = 0
        self.failed = 0

    def query_count(self):
        return self.count

    def query_failed(self):
        return self.failed

    async def async_get_json(self, url):
        self.urls.append(url)
        self.count += 1
        payload = self.payloads.pop(0)
        if payload is None:
            self.failed += 1
        return payload


def make_query(scenes=None, refresh=7):
    scenes = scenes or [{"name": "Top", "exclude_tag_ids": []}]
    return PolyMarketQuery(
        {
            "name": "My Markets",
            "unique_id": "uid",
            "refresh": refresh,
            "limit": 5,
            "scenes": scenes,
        }
    )


def market(title, price, vol24=10, active=True, **extra):
    data = {
        "active": active,
        "closed": False,
        "groupItemTitle": title,
        "icon": "m.png",
        "volume": "100.5",
        "volume24hr": vol24,
        "liquidityNum": "50.25",
        "outcomePrices": json.dumps([str(price), "0.1"]),
        "updatedAt": "2024-01-02",
    }
    data.update(extra)
    return data


def event(title="Ev", markets=None, active=True, end="2030-01-01", **extra):
    data = {
        "active": active,
        "closed": False,
        "title": title,
        "icon": "e.png",
        "volume": "1000",
        "volume24hr": "200.5",
        "liquidity": "300",
        "updatedAt": "2024-01-03",
        "markets": markets if markets is not None else [],
    }
    if end is not None:
        data["endDate"] = end
    data.update(extra)
    return data


@pytest.fixture
async def hass(tmp_path):
    h = HomeAssistant(str(tmp_path))
    frame.async_setup(h)
    yield h
    await h.async_stop(force=True)


def make_coordinator(hass, payloads, query=None):
    coordinator = PolyMarketDataUpdateCoordinator(hass, query or make_query())
    coordinator._api = FakeApi(payloads)
    return coordinator


async def test_init_uses_query_name_and_refresh(hass):
    coordinator = PolyMarketDataUpdateCoordinator(hass, make_query(refresh=7))
    assert coordinator.name == "My Markets"
    assert coordinator.update_interval.total_seconds() == 7 * 60


async def test_async_setup_does_nothing_observable(hass):
    coordinator = make_coordinator(hass, [])
    assert await coordinator._async_setup() is None


def test_events_data_append():
    data = EventsData("s", 1, 0, "u", datetime(2024, 1, 1))
    ev = EventData(True, False, "t", "i", 1.0, 2.0, 3.0, "e", "u")
    assert data.events == []
    data.append(ev)
    assert data.events == [ev]
    assert ev.markets == []


async def test_update_parses_event_and_markets_sorted_and_filtered(hass):
    payload = [
        event(
            "Election",
            markets=[
                market("Low", 0.2),
                market("High", 0.75),
                market("Dead", 0.99, vol24=0),
                market("Inactive", 0.9, active=False),
                market("Mid", 0.5, icon=None),
            ],
        )
    ]
    coordinator = make_coordinator(hass, [payload])
    before = datetime.now()
    data = await coordinator._async_update_data()

    assert isinstance(data, EventsData)
    assert before <= data.timestamp <= datetime.now()
    assert data.scene == "Top"
    assert data.query_count == 1
    assert data.query_failed == 0
    assert data.query_url == f"{HEAD}&limit=5"
    assert coordinator._api.urls == [data.query_url]

    assert len(data.events) == 1
    ev = data.events[0]
    assert ev.active is True
    assert ev.closed is False
    assert ev.title == "Election"
    assert ev.icon == "e.png"
    assert ev.volume == 1000.0
    assert ev.volume_24hr == 200.5
    assert ev.liquidity == 300.0
    assert ev.ends_at == "2030-01-01"
    assert ev.updated_at == "2024-01-03"

    assert [m.title for m in ev.markets] == ["High", "Mid", "Low"]
    high = ev.markets[0]
    assert isinstance(high, MarketData)
    assert high.active is True
    assert high.closed is False
    assert high.icon == "m.png"
    assert high.volume == 100.5
    assert high.volume_24hr == 10.0
    assert high.liquidity == 50.25
    assert high.win_price == pytest.approx(75.0)
    assert high.updated_at == "2024-01-02"
    assert ev.markets[1].icon is None
    assert ev.markets[2].win_price == pytest.approx(20.0)


async def test_market_without_icon_key_defaults_to_empty_string(hass):
    m = market("NoIcon", 0.4)
    del m["icon"]
    coordinator = make_coordinator(hass, [[event(markets=[m])]])
    data = await coordinator._async_update_data()
    assert data.events[0].markets[0].icon == ""


async def test_inactive_events_and_events_without_end_date_are_skipped(hass):
    payload = [
        event("Inactive", active=False, markets=[market("a", 0.1)]),
        event("NoEnd", end=None, markets=[market("b", 0.1)]),
        event("Keep", markets=[market("c", 0.3)]),
    ]
    coordinator = make_coordinator(hass, [payload])
    data = await coordinator._async_update_data()
    assert [e.title for e in data.events] == ["Keep"]


async def test_empty_response_gives_empty_events(hass):
    coordinator = make_coordinator(hass, [[]])
    data = await coordinator._async_update_data()
    assert data.events == []
    assert data.query_count == 1


async def test_scenes_rotate_across_updates(hass):
    query = make_query(
        scenes=[
            {"name": "A", "tag_slug": "politics", "exclude_tag_ids": []},
            {"name": "B", "exclude_tag_ids": ["1", "2"]},
        ]
    )
    coordinator = make_coordinator(hass, [[], [], []], query)
    scenes = [(await coordinator._async_update_data()).scene for _ in range(3)]
    assert scenes == ["A", "B", "A"]
    assert coordinator._api.urls == [
        f"{HEAD}&limit=5&tag_slug=politics",
        f"{HEAD}&limit=5&exclude_tag_id=1&exclude_tag_id=2",
        f"{HEAD}&limit=5&tag_slug=politics",
    ]


async def test_failed_api_call_marks_refresh_unsuccessful(hass):
    coordinator = make_coordinator(hass, [None])
    await coordinator.async_refresh()
    assert coordinator.last_update_success is False
    assert coordinator.data is None
    assert coordinator._api.failed == 1


async def test_refresh_success_publishes_data(hass):
    coordinator = make_coordinator(hass, [[event("X", markets=[market("m", 0.6)])]])
    await coordinator.async_refresh()
    assert coordinator.last_update_success is True
    assert coordinator.data.events[0].title == "X"


def debug_messages(caplog):
    return [
        r.getMessage()
        for r in caplog.records
        if r.levelno == logging.DEBUG and r.name == "custom_components.polymarket"
    ]


async def test_init_creates_real_api_binds_hass_and_logs(hass, caplog):
    caplog.set_level(logging.DEBUG, logger="custom_components.polymarket")
    coordinator = PolyMarketDataUpdateCoordinator(hass, make_query())
    assert coordinator.hass is hass
    assert isinstance(coordinator._api, PolymarketApi)
    assert debug_messages(caplog) == ["Polymarket --init-- My Markets"]


async def test_async_setup_logs_literal_message(hass, caplog):
    coordinator = make_coordinator(hass, [])
    caplog.set_level(logging.DEBUG, logger="custom_components.polymarket")
    await coordinator._async_setup()
    assert debug_messages(caplog) == ["Polymarket --_async_setup-- {self.name}"]


async def test_update_logs_name_and_query_count(hass, caplog):
    coordinator = make_coordinator(hass, [[]])
    coordinator._api.count = 4
    caplog.set_level(logging.DEBUG, logger="custom_components.polymarket")
    await coordinator._async_update_data()
    assert debug_messages(caplog) == ["Polymarket My Markets --_async_update_data-- 4"]


async def test_closed_flags_and_volume_boundary(hass):
    payload = [
        event(
            "Closed",
            closed=True,
            markets=[
                market("One", 0.3, vol24=1, closed=True),
                market("Half", 0.4, vol24=0.5),
                market("Zero", 0.5, vol24=0),
            ],
        )
    ]
    coordinator = make_coordinator(hass, [payload])
    data = await coordinator._async_update_data()
    ev = data.events[0]
    assert ev.closed is True
    assert [m.title for m in ev.markets] == ["Half", "One"]
    by_title = {m.title: m for m in ev.markets}
    assert by_title["One"].closed is True
    assert by_title["Half"].closed is False
