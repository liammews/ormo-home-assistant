"""Whether each machine's Ormo agent is up to date."""

from __future__ import annotations

from homeassistant.components.update import UpdateEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OrmoConfigEntry, OrmoCoordinator
from .entity import OrmoMachineEntity, add_entities_as_machines_appear

PARALLEL_UPDATES = 0

RELEASES_URL = "https://github.com/liammews/ormo-agent/releases"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OrmoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    add_entities_as_machines_appear(
        coordinator,
        async_add_entities,
        lambda machine_id, _machine: [
            (f"{machine_id}_agent", lambda: OrmoAgentUpdate(coordinator, machine_id))
        ],
    )


class OrmoAgentUpdate(OrmoMachineEntity, UpdateEntity):
    """The agent's version against the newest release. Updating happens on the machine."""

    _attr_translation_key = "agent"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_title = "Ormo agent"
    _attr_release_url = RELEASES_URL
    _needs_online = False

    def __init__(self, coordinator: OrmoCoordinator, machine_id: str) -> None:
        super().__init__(coordinator, machine_id, "agent")

    @property
    def installed_version(self) -> str | None:
        return (self.machine or {}).get("agentVersion")

    @property
    def latest_version(self) -> str | None:
        # Until the release is known, report "up to date" rather than nothing.
        return self.coordinator.data.latest_agent_version or self.installed_version

    @property
    def release_summary(self) -> str | None:
        if self.latest_version == self.installed_version:
            return None
        return "Update it from the machine's settings in Ormo, next to Agent version."
