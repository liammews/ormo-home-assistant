"""Whether each Ormo machine is online."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import OrmoConfigEntry, OrmoCoordinator
from .entity import OrmoMachineEntity, add_entities_as_machines_appear

PARALLEL_UPDATES = 0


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
            (f"{machine_id}_status", lambda: OrmoStatusSensor(coordinator, machine_id))
        ],
    )


class OrmoStatusSensor(OrmoMachineEntity, BinarySensorEntity):
    """On while the machine reports to Ormo: shows as Connected or Disconnected."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_translation_key = "status"
    _needs_online = False

    def __init__(self, coordinator: OrmoCoordinator, machine_id: str) -> None:
        super().__init__(coordinator, machine_id, "status")

    @property
    def is_on(self) -> bool:
        return self.online

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        machine = self.machine or {}
        return {"last_seen": machine.get("lastSeenAt"), "hostname": machine.get("hostname")}
