from datetime import datetime
from typing import ClassVar

import homeassistant  # noqa: F401
import pytest
import voluptuous as vol

from custom_components.polymarket import sensor as sensor_module
from custom_components.polymarket.const import ATTRIBUTION, DOMAIN
from custom_components.polymarket.coordinator import EventData, EventsData, MarketData
from custom_components.polymarket.sensor import (
    PLATFORM_SCHEMA,
    PolymarketSensor,
    async_setup_platform,
)

TIMESTAMP = datetime(2026, 1, 2, 3, 4, 5)


class FakeCoordinator:
    instances: ClassVar[list] = []

    def __init__(self, hass, query):
        self.hass = hass
        self.query = query
        self.refreshed = 0
        self.data = make_data()
        self.last_update_success = True
        FakeCoordinator.instances.append(self)

    async def async_refresh(self):
        self.refreshed += 1

    def async_add_listener(self, update_callback, context=None):
        return lambda: None


def make_market(title="Yes", win_price=62.5):
    return MarketData(
        active=True,
        closed=False,
        title=title,
        icon="m.png",
        volume=10.5,
        volume_24hr=3.25,
        liquidity=99.0,
        win_price=win_price,
        updated_at="2026-01-01T00:00:00Z",
    )


def make_event(markets):
    return EventData(
        active=True,
        closed=False,
        title="Big Event",
        icon="e.png",
        volume=1000.0,
        volume_24hr=200.0,
        liquidity=50.0,
        ends_at="2026-12-31T00:00:00Z",
        updated_at="2026-01-01T12:00:00Z",
        markets=markets,
    )


def make_data(events=None):
    return EventsData(
        scene="politics",
        query_count=7,
        query_failed=2,
        query_url="http://example/events",
        timestamp=TIMESTAMP,
        events=events if events is not None else [],
    )


def valid_config(**extra):
    config = {"platform": "polymarket", "name": "PM", "unique_id": "pm_1"}
    config.update(extra)
    return config


@pytest.fixture(autouse=True)
def fake_coordinator(monkeypatch):
    FakeCoordinator.instances = []
    monkeypatch.setattr(sensor_module, "PolyMarketDataUpdateCoordinator", FakeCoordinator)
    return FakeCoordinator


def test_schema_applies_defaults():
    result = PLATFORM_SCHEMA(valid_config())

    assert result["name"] == "PM"
    assert result["unique_id"] == "pm_1"
    assert result["refresh"] == 5
    assert result["limit"] == 5
    assert result["scenes"] == []


def test_schema_coerces_numbers_and_scenes():
    result = PLATFORM_SCHEMA(
        valid_config(
            refresh="10",
            limit="3",
            scenes=[
                {"name": "a", "tag_slug": "sports", "exclude_tag_ids": "1"},
                {"name": "b"},
            ],
        )
    )

    assert result["refresh"] == 10
    assert result["limit"] == 3
    assert result["scenes"] == [
        {"name": "a", "tag_slug": "sports", "exclude_tag_ids": ["1"]},
        {"name": "b", "exclude_tag_ids": []},
    ]


def test_schema_wraps_single_scene_in_list():
    result = PLATFORM_SCHEMA(valid_config(scenes={"name": "solo"}))

    assert result["scenes"] == [{"name": "solo", "exclude_tag_ids": []}]


@pytest.mark.parametrize("missing", ["name", "unique_id"])
def test_schema_rejects_missing_required(missing):
    config = valid_config()
    del config[missing]

    with pytest.raises(vol.Invalid):
        PLATFORM_SCHEMA(config)


def test_schema_rejects_non_numeric_refresh():
    with pytest.raises(vol.Invalid):
        PLATFORM_SCHEMA(valid_config(refresh="abc"))


def test_schema_rejects_scene_without_name():
    with pytest.raises(vol.Invalid):
        PLATFORM_SCHEMA(valid_config(scenes=[{"tag_slug": "x"}]))


async def test_setup_platform_adds_one_sensor_after_refresh(fake_coordinator):
    config = PLATFORM_SCHEMA(valid_config(scenes=[{"name": "politics"}]))
    added = []
    calls = []

    def add_entities(entities, update_before_add=False):
        calls.append(update_before_add)
        added.extend(entities)

    await async_setup_platform(object(), config, add_entities)

    assert len(fake_coordinator.instances) == 1
    coordinator = fake_coordinator.instances[0]
    assert coordinator.refreshed == 1
    assert len(added) == 1
    assert calls == [False]
    entity = added[0]
    assert isinstance(entity, PolymarketSensor)
    assert entity.name == "PM"
    assert entity.unique_id == "pm_1"
    assert entity.coordinator is coordinator


def test_name_and_unique_id():
    sensor = PolymarketSensor(FakeCoordinator(None, None), "Sensor Name", "uid-9")

    assert sensor.name == "Sensor Name"
    assert sensor.unique_id == "uid-9"


def test_attributes_without_events():
    coordinator = FakeCoordinator(None, None)
    coordinator.data = make_data()
    sensor = PolymarketSensor(coordinator, "n", "u")

    assert sensor.extra_state_attributes == {
        "attribution": ATTRIBUTION,
        "domain": DOMAIN,
        "scene": "politics",
        "url": "http://example/events",
        "queryCount": 7,
        "queryFailed": 2,
        "timestamp": TIMESTAMP,
        "events": [],
    }


def test_attributes_with_events_and_markets():
    coordinator = FakeCoordinator(None, None)
    coordinator.data = make_data(
        [
            make_event([make_market("Yes", 62.5), make_market("No", 37.5)]),
            make_event([]),
        ]
    )
    sensor = PolymarketSensor(coordinator, "n", "u")

    attrs = sensor.extra_state_attributes

    assert attrs["attribution"] == "Data provided by Polymarket"
    assert attrs["domain"] == "polymarket"
    assert len(attrs["events"]) == 2
    first, second = attrs["events"]
    assert first == {
        "active": True,
        "closed": False,
        "title": "Big Event",
        "icon": "e.png",
        "volume": 1000.0,
        "volume24hr": 200.0,
        "liquidity": 50.0,
        "endsAt": "2026-12-31T00:00:00Z",
        "updatedAt": "2026-01-01T12:00:00Z",
        "markets": [
            {
                "active": True,
                "closed": False,
                "title": "Yes",
                "volume": 10.5,
                "volume24hr": 3.25,
                "liquidity": 99.0,
                "winPrice": 62.5,
                "updatedAt": "2026-01-01T00:00:00Z",
            },
            {
                "active": True,
                "closed": False,
                "title": "No",
                "volume": 10.5,
                "volume24hr": 3.25,
                "liquidity": 99.0,
                "winPrice": 37.5,
                "updatedAt": "2026-01-01T00:00:00Z",
            },
        ],
    }
    assert second["markets"] == []


def test_attributes_reflect_updated_coordinator_data():
    coordinator = FakeCoordinator(None, None)
    sensor = PolymarketSensor(coordinator, "n", "u")
    assert sensor.extra_state_attributes["events"] == []

    coordinator.data = make_data([make_event([make_market()])])

    assert len(sensor.extra_state_attributes["events"]) == 1
    assert sensor.extra_state_attributes["events"][0]["markets"][0]["winPrice"] == 62.5


async def test_setup_platform_passes_hass_and_query_and_logs(fake_coordinator, caplog):
    config = PLATFORM_SCHEMA(valid_config(scenes=[{"name": "politics"}]))
    hass = object()
    kwargs_seen = []

    def add_entities(entities, **kwargs):
        kwargs_seen.append(kwargs)

    with caplog.at_level("DEBUG", logger="custom_components.polymarket"):
        await async_setup_platform(hass, config, add_entities)

    coordinator = fake_coordinator.instances[0]
    assert coordinator.hass is hass
    assert coordinator.query.name() == "PM"
    assert coordinator.query.unique_id() == "pm_1"
    assert kwargs_seen == [{"update_before_add": False}]

    records = [r for r in caplog.records if r.name == "custom_components.polymarket"]
    debug = [r for r in records if r.levelname == "DEBUG"]
    info = [r for r in records if r.levelname == "INFO"]
    assert [r.getMessage() for r in debug] == [f"Polymarket --sensor-- {config}."]
    assert [r.getMessage() for r in info] == [f"Polymarket sensor addd: {coordinator.query}."]
