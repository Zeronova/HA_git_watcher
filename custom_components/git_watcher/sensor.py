"""Sensor platform for Git Watcher."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GitWatcherCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Git Watcher sensors."""
    coordinator: GitWatcherCoordinator = hass.data[DOMAIN][entry.entry_id]
    repo = entry.data["repository"]

    entities = [
        GitVersionSensor(coordinator, repo),
        GitReleaseDateSensor(coordinator, repo),
        GitDaysSinceSensor(coordinator, repo),
        GitCommitsSinceSensor(coordinator, repo),
        GitStarsSensor(coordinator, repo),
        GitReleaseUrlSensor(coordinator, repo),
    ]
    async_add_entities(entities)


class GitWatcherSensor(CoordinatorEntity, SensorEntity):
    """Base sensor for Git Watcher."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._repo = repo
        # Device name: owner/repo
        self._device_name = repo

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device info linking sensors to the repo device."""
        data = self.coordinator.data or {}
        return {
            "identifiers": {(DOMAIN, self._repo)},
            "name": self._device_name,
            "manufacturer": data.get("name", self._repo),
            "model": "GitHub Repository",
            "sw_version": data.get("version", "?"),
            "configuration_url": f"https://github.com/{self._repo}",
        }


class GitVersionSensor(GitWatcherSensor):
    """Latest release version tag."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_version"
        self._attr_name = f"{repo} Version"
        self._attr_icon = "mdi:tag"
        self._attr_entity_registry_enabled_default = True
        self._attr_translation_key = "version"

    @property
    def native_value(self) -> str | None:
        """Return the latest release version."""
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("version") or "—"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return attributes."""
        data = self.coordinator.data or {}
        attrs = {}
        if data.get("prerelease") is not None:
            attrs["prerelease"] = data["prerelease"]
        if data.get("release_body"):
            attrs["release_notes"] = data["release_body"]
        return attrs


class GitReleaseDateSensor(GitWatcherSensor):
    """Date of the latest release."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_release_date"
        self._attr_name = f"{repo} Release Date"
        self._attr_icon = "mdi:calendar"
        self._attr_entity_registry_enabled_default = True
        self._attr_device_class = SensorDeviceClass.TIMESTAMP
        self._attr_translation_key = "release_date"

    @property
    def native_value(self) -> datetime | None:
        """Return the release date as a datetime."""
        data = self.coordinator.data
        if data is None:
            return None
        release_date = data.get("release_date")
        if not release_date:
            return None
        try:
            dt = datetime.fromisoformat(release_date)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, TypeError):
            return None


class GitDaysSinceSensor(GitWatcherSensor):
    """Days since the latest release."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_days_since"
        self._attr_name = f"{repo} Days Since Release"
        self._attr_icon = "mdi:clock-outline"
        self._attr_entity_registry_enabled_default = True
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_native_unit_of_measurement = "d"
        self._attr_translation_key = "days_since"

    @property
    def native_value(self) -> int | None:
        """Return days since latest release."""
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("days_since")


class GitCommitsSinceSensor(GitWatcherSensor):
    """Commits since the latest release."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_commits_since"
        self._attr_name = f"{repo} Commits Since Release"
        self._attr_icon = "mdi:source-commit"
        self._attr_entity_registry_enabled_default = True
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_translation_key = "commits_since"

    @property
    def native_value(self) -> int | None:
        """Return commits since latest release."""
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("commits_since")


class GitStarsSensor(GitWatcherSensor):
    """Repository star count."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_stars"
        self._attr_name = f"{repo} Stars"
        self._attr_icon = "mdi:star"
        self._attr_entity_registry_enabled_default = True
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_translation_key = "stars"

    @property
    def native_value(self) -> int | None:
        """Return star count."""
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("stars", 0)


class GitReleaseUrlSensor(GitWatcherSensor):
    """URL of the latest release."""

    def __init__(self, coordinator: GitWatcherCoordinator, repo: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_release_url"
        self._attr_name = f"{repo} Release URL"
        self._attr_icon = "mdi:link-variant"
        self._attr_entity_registry_enabled_default = False  # Disabled by default
        self._attr_translation_key = "release_url"

    @property
    def native_value(self) -> str | None:
        """Return the release URL."""
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("release_url")
