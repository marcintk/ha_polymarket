import pytest

from custom_components.polymarket.query import PolyMarketQuery

BASE = "http://gamma-api.polymarket.com/events?ascending=false&order=volume24hr&active=true&closed=false&limit=5"


def _entry(scenes):
    return {
        "name": "My Query",
        "unique_id": "abc-123",
        "refresh": 15,
        "limit": 5,
        "scenes": scenes,
    }


def _scene(name, tag_slug=None, exclude=()):
    scene = {"name": name, "exclude_tag_ids": list(exclude)}
    if tag_slug is not None:
        scene["tag_slug"] = tag_slug
    return scene


def test_simple_accessors() -> None:
    query = PolyMarketQuery(_entry([_scene("a")]))

    assert query.name() == "My Query"
    assert query.unique_id() == "abc-123"
    assert query.refresh_mins() == 15


@pytest.mark.parametrize(
    ("scene", "expected"),
    [
        (_scene("plain"), ("plain", BASE)),
        (_scene("tagged", tag_slug="politics"), ("tagged", BASE + "&tag_slug=politics")),
        (_scene("excl", exclude=["1"]), ("excl", BASE + "&exclude_tag_id=1")),
        (
            _scene("both", tag_slug="sports", exclude=["1", "22"]),
            ("both", BASE + "&tag_slug=sports&exclude_tag_id=1&exclude_tag_id=22"),
        ),
    ],
)
def test_api_url_scene_variants(scene, expected) -> None:
    assert PolyMarketQuery(_entry([scene])).api_url() == expected


def test_api_url_without_update_next_does_not_rotate() -> None:
    query = PolyMarketQuery(_entry([_scene("a"), _scene("b", tag_slug="x")]))

    assert query.api_url() == ("a", BASE)
    assert query.api_url(False) == ("a", BASE)


def test_api_url_update_next_rotates_and_wraps() -> None:
    query = PolyMarketQuery(
        _entry([_scene("a"), _scene("b", tag_slug="x"), _scene("c", exclude=["9"])])
    )

    assert query.api_url(True) == ("a", BASE)
    assert query.api_url(True) == ("b", BASE + "&tag_slug=x")
    assert query.api_url(True) == ("c", BASE + "&exclude_tag_id=9")
    assert query.api_url(True) == ("a", BASE)


def test_api_url_with_no_scenes_falls_back_to_empty_scene() -> None:
    query = PolyMarketQuery(_entry([]))

    assert query.api_url() == ("", BASE)
