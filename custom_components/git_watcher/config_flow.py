"""Config flow for Git Watcher integration."""

from __future__ import annotations

import logging
import re
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult

from .const import DOMAIN, GITHUB_API_BASE, USER_AGENT

_LOGGER = logging.getLogger(__name__)

REPO_PATTERN = re.compile(r"(?:https?://github\.com/)?([^/]+/[^/]+?)(?:/.*)?$")


def parse_repo_url(user_input: str) -> str | None:
    """Extract owner/repo from a GitHub URL or shorthand."""
    match = REPO_PATTERN.match(user_input.strip())
    if match:
        return match.group(1).rstrip("/")
    return None


class GitWatcherConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Git Watcher."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            repo = parse_repo_url(user_input[CONF_NAME])
            if not repo:
                errors["base"] = "invalid_repo"
            else:
                # Validate by fetching repo info
                try:
                    valid = await self._validate_repo(repo)
                    if not valid:
                        errors["base"] = "not_found"
                except aiohttp.ClientError:
                    errors["base"] = "cannot_connect"

                if not errors:
                    # Normalize name: keep as owner/repo
                    entry_title = user_input.get("name", repo)
                    await self.async_set_unique_id(repo)
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=entry_title,
                        data={
                            "repository": repo,
                            CONF_NAME: user_input.get(CONF_NAME, repo),
                        },
                    )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "hint": "z.B. HKUDS/nanobot oder https://github.com/HKUDS/nanobot"
            },
        )

    async def _validate_repo(self, repo: str) -> bool:
        """Check if the GitHub repo exists."""
        url = f"{GITHUB_API_BASE}/repos/{repo}"
        headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github.v3+json"}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=10) as resp:
                return resp.status == 200
