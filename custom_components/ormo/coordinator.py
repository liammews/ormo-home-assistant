"""Polls Ormo for every machine's latest readings."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import OrmoAuthError, OrmoClient, OrmoError
from .const import DOMAIN, RELEASE_INTERVAL, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type OrmoConfigEntry = ConfigEntry[OrmoCoordinator]


@dataclass
class OrmoData:
    """What one poll returns."""

    machines: dict[str, dict[str, Any]] = field(default_factory=dict)
    latest_agent_version: str | None = None


class OrmoCoordinator(DataUpdateCoordinator[OrmoData]):
    """Fetches machines every 30 seconds, and the latest agent release hourly."""

    config_entry: OrmoConfigEntry

    def __init__(self, hass: HomeAssistant, entry: OrmoConfigEntry, client: OrmoClient) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        self._latest_agent_version: str | None = None
        self._release_checked: datetime | None = None

    async def _async_update_data(self) -> OrmoData:
        try:
            machines = await self.client.machines()
        except OrmoAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except OrmoError as err:
            raise UpdateFailed(str(err)) from err

        now = dt_util.utcnow()
        if self._release_checked is None or now - self._release_checked >= RELEASE_INTERVAL:
            try:
                self._latest_agent_version = await self.client.latest_agent_version()
                self._release_checked = now
            except OrmoError as err:
                # Not worth failing the poll over: keep the last known version.
                _LOGGER.debug("Couldn't check the latest agent release: %s", err)

        return OrmoData(
            machines={m["id"]: m for m in machines if m.get("id")},
            latest_agent_version=self._latest_agent_version,
        )
