"""DataUpdateCoordinator for GitHub Radar."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone

import aiohttp
import async_timeout

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, GITHUB_API_BASE, USER_AGENT, DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class GitHubRadarCoordinator(DataUpdateCoordinator):
    """Fetch GitHub repo data via API."""

    def __init__(self, hass: HomeAssistant, repo: str) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}-{repo}",
            update_interval=timedelta(minutes=DEFAULT_SCAN_INTERVAL),
        )
        self.repo = repo
        self._headers = {
            "User-Agent": USER_AGENT,
            "Accept": "application/vnd.github.v3+json",
        }

    async def _async_update_data(self) -> dict:
        """Fetch data from GitHub API."""
        try:
            async with async_timeout.timeout(15):
                return await self._fetch_all()
        except aiohttp.ClientResponseError as err:
            raise UpdateFailed(f"GitHub API error ({err.status}): {err.message}") from err
        except aiohttp.ClientError as err:
            raise UpdateFailed(f"Network error: {err}") from err
        except asyncio.TimeoutError as err:
            raise UpdateFailed("Request timed out") from err

    async def _fetch_all(self) -> dict:
        """Fetch repo data, latest release, and commit comparison."""
        data: dict = {}
        repo_url = f"{GITHUB_API_BASE}/repos/{self.repo}"
        releases_url = f"{GITHUB_API_BASE}/repos/{self.repo}/releases/latest"
        tag_name = None

        async with aiohttp.ClientSession() as session:
            # --- Repo info ---
            async with session.get(repo_url, headers=self._headers) as resp:
                if resp.status == 200:
                    repo_data = await resp.json()
                    data["name"] = repo_data.get("full_name", self.repo)
                    data["stars"] = repo_data.get("stargazers_count", 0)
                    data["forks"] = repo_data.get("forks_count", 0)
                    data["open_issues"] = repo_data.get("open_issues_count", 0)
                    data["default_branch"] = repo_data.get("default_branch", "main")
                    data["pushed_at"] = repo_data.get("pushed_at")
                    data["language"] = repo_data.get("language")
                    data["license"] = (
                        repo_data.get("license", {}).get("spdx_id")
                        if repo_data.get("license")
                        else None
                    )
                else:
                    data["name"] = self.repo

            # --- Latest release ---
            async with session.get(releases_url, headers=self._headers) as resp:
                if resp.status == 200:
                    release = await resp.json()
                    tag_name = release.get("tag_name", "?")
                    published = release.get("published_at") or release.get("created_at")
                    data["version"] = tag_name
                    data["release_date"] = published
                    data["release_url"] = release.get("html_url", "")
                    data["prerelease"] = release.get("prerelease", False)
                else:
                    data["version"] = None
                    data["release_date"] = None
                    data["release_url"] = None
                    data["prerelease"] = None

            # --- Commits since latest release ---
            if tag_name:
                compare_url = (
                    f"{GITHUB_API_BASE}/repos/{self.repo}/compare/{tag_name}...HEAD"
                )
                async with session.get(compare_url, headers=self._headers) as resp:
                    if resp.status == 200:
                        compare = await resp.json()
                        data["commits_since"] = compare.get("ahead_by", 0)
                    else:
                        data["commits_since"] = None
            else:
                data["commits_since"] = None

        # --- Days since release (calculated) ---
        if data.get("release_date"):
            try:
                released = datetime.fromisoformat(data["release_date"])
                if released.tzinfo is None:
                    released = released.replace(tzinfo=timezone.utc)
                now = datetime.now(timezone.utc)
                data["days_since"] = (now - released).days
            except (ValueError, TypeError):
                data["days_since"] = None
        else:
            data["days_since"] = None

        _LOGGER.debug("Fetched data for %s", self.repo)
        return data
