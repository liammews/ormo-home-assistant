"""Constants for the Ormo integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "ormo"

CONF_URL: Final = "url"

DEFAULT_URL: Final = "https://stage.ormo.dev"

# Ormo keeps a key's requests under 10,000 a day; every 30 seconds is 2,880.
UPDATE_INTERVAL: Final = timedelta(seconds=30)

# The latest agent release changes rarely, so it is checked once an hour.
RELEASE_INTERVAL: Final = timedelta(hours=1)
