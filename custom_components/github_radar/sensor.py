"""Sensor platform for GitHub Radar."""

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
from .coordinator import GitHubRadarCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up GitHub Radar sensors."""
    coordinator: GitHubRadarCoordinator = hass.data[DOMAIN][entry.entry_id]
    repo = entry.data["repository"]

    entities = [
        GitHubVersionSensor(coordinator, repo),
        GitHubReleaseDateSensor(coordinator, repo),
        GitHubDaysSinceSensor(coordinator, repo),
        GitHubCommitsSinceSensor(coordinator, repo),
        GitHubStarsSensor(coordinator, repo),
        GitHubIssuesSensor(coordinator, repo),
        GitHubLastCommitSensor(coordinator, repo),
    ]
    async_add_entities(entities)


class GitHubRadarSensor(CoordinatorEntity, SensorEntity):
    """Base sensor for GitHub Radar."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator)
        self._repo = repo
        self._device_name = repo

    @property
    def device_info(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        return {
            "identifiers": {(DOMAIN, self._repo)},
            "name": self._device_name,
            "manufacturer": "GitHub",
            "model": "Repository",
            "sw_version": data.get("version", "?"),
            "configuration_url": f"https://github.com/{self._repo}",
        }


class GitHubVersionSensor(GitHubRadarSensor):
    """Latest release version tag."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_version"
        self._attr_name = f"{repo} Version"
        self._attr_icon = "mdi:tag"
        self._attr_translation_key = "version"

    @property
    def native_value(self) -> str | None:
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("version") or "—"


class GitHubReleaseDateSensor(GitHubRadarSensor):
    """Date of the latest release."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_release_date"
        self._attr_name = f"{repo} Release Date"
        self._attr_icon = "mdi:calendar"
        self._attr_device_class = SensorDeviceClass.TIMESTAMP
        self._attr_translation_key = "release_date"

    @property
    def native_value(self) -> datetime | None:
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


class GitHubDaysSinceSensor(GitHubRadarSensor):
    """Days since the latest release."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_days_since"
        self._attr_name = f"{repo} Days Since Release"
        self._attr_icon = "mdi:clock-outline"
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_native_unit_of_measurement = "d"
        self._attr_translation_key = "days_since"

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("days_since")


class GitHubCommitsSinceSensor(GitHubRadarSensor):
    """Commits since the latest release."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_commits_since"
        self._attr_name = f"{repo} Commits Since Release"
        self._attr_icon = "mdi:source-commit"
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_translation_key = "commits_since"

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("commits_since")


class GitHubStarsSensor(GitHubRadarSensor):
    """Repository star count."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_stars"
        self._attr_name = f"{repo} Stars"
        self._attr_icon = "mdi:star"
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_entity_registry_enabled_default = False
        self._attr_translation_key = "stars"

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("stars", 0)


class GitHubIssuesSensor(GitHubRadarSensor):
    """Open issues count."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_issues"
        self._attr_name = f"{repo} Open Issues"
        self._attr_icon = "mdi:alert-circle-outline"
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_entity_registry_enabled_default = False
        self._attr_translation_key = "issues"

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if data is None:
            return None
        return data.get("open_issues", 0)


class GitHubLastCommitSensor(GitHubRadarSensor):
    """Last push/commit timestamp."""

    def __init__(self, coordinator: GitHubRadarCoordinator, repo: str) -> None:
        super().__init__(coordinator, repo)
        self._attr_unique_id = f"{repo}_last_commit"
        self._attr_name = f"{repo} Last Commit"
        self._attr_icon = "mdi:source-commit-end"
        self._attr_device_class = SensorDeviceClass.TIMESTAMP
        self._attr_entity_registry_enabled_default = True
        self._attr_translation_key = "last_commit"

    @property
    def native_value(self) -> datetime | None:
        data = self.coordinator.data
        if data is None:
            return None
        pushed = data.get("pushed_at")
        if not pushed:
            return None
        try:
            dt = datetime.fromisoformat(pushed)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, TypeError):
            return None
