"""API Query for PolyMarket integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .const import (
    CONF_LIMIT,
    CONF_NAME,
    CONF_REFRESH,
    CONF_SCENE_EXCLUDE_TAG_IDS,
    CONF_SCENE_NAME,
    CONF_SCENE_TAG_SLUG,
    CONF_SCENES,
    CONF_UNIQUE_ID,
    URL_EVENTS,
    URL_HEAD,
)


class PolyMarketQueryScene:
    def __init__(self, entry: Mapping[str, Any]):
        self._scene_name: str = entry[CONF_SCENE_NAME]
        self._tag_slug: str | None = entry.get(CONF_SCENE_TAG_SLUG)
        self._exclude_tag_ids: list[str] = entry[CONF_SCENE_EXCLUDE_TAG_IDS]

    def api_url(self) -> tuple[str, str]:
        return self._scene_name, f"{self._tag_slug_url()}{self._exclude_tag_ids_url()}"

    def _tag_slug_url(self) -> str:
        if self._tag_slug is not None:
            return f"&tag_slug={self._tag_slug}"
        return ""

    def _exclude_tag_ids_url(self) -> str:
        if len(self._exclude_tag_ids) > 0:
            return "&" + "&".join(f"exclude_tag_id={tag_id}" for tag_id in self._exclude_tag_ids)
        return ""


class PolyMarketQuery:
    def __init__(self, entry: Mapping[str, Any]):
        self._name: str = entry[CONF_NAME]
        self._unique_id: str = entry[CONF_UNIQUE_ID]
        self._refresh_mins: int = entry[CONF_REFRESH]
        self._limit: int = entry[CONF_LIMIT]
        self._scenes: list[PolyMarketQueryScene] = [
            PolyMarketQueryScene(scene) for scene in entry[CONF_SCENES]
        ]
        self._current: int = 0

    def name(self) -> str:
        return self._name

    def unique_id(self) -> str:
        return self._unique_id

    def refresh_mins(self) -> int:
        return self._refresh_mins

    def api_url(self, update_next: bool = False) -> tuple[str, str]:
        scene_name, scene_url = self._scene_url(self._current)
        if update_next:
            self._current = (self._current + 1) % len(self._scenes)

        return scene_name, f"{URL_HEAD}{URL_EVENTS}&limit={self._limit}{scene_url}"

    def _scene_url(self, id: int) -> tuple[str, str]:
        if id < len(self._scenes):
            return self._scenes[id].api_url()
        return "", ""
