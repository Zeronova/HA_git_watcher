"""Constants for the Git Watcher integration."""

DOMAIN = "git_watcher"

# Config flow keys
CONF_REPO = "repository"
CONF_NAME = "name"

# Defaults
DEFAULT_SCAN_INTERVAL = 60  # minutes (GitHub unauthenticated rate limit: 60/hr)

# API base
GITHUB_API_BASE = "https://api.github.com"
GITHUB_RELEASES_LATEST = "https://github.com/{owner}/{repo}/releases/latest"

# User-Agent header (required by GitHub API)
USER_AGENT = "HA-GitWatcher/0.1.0"

# Sensor types
SENSOR_VERSION = "version"
SENSOR_RELEASE_DATE = "release_date"
SENSOR_DAYS_SINCE = "days_since"
SENSOR_COMMITS_SINCE = "commits_since"
SENSOR_STARS = "stars"
SENSOR_RELEASE_URL = "release_url"
