"""What every Ormo entity shares: its machine, as a Home Assistant device."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import OrmoCoordinator

OS_NAMES = {"linux": "Linux", "darwin": "macOS", "windows": "Windows"}


class OrmoMachineEntity(CoordinatorEntity[OrmoCoordinator]):
    """An entity for one Ormo machine."""

    _attr_has_entity_name = True

    # Readings are stale once a machine stops reporting, so they go unavailable then.
    # The status sensor and the agent update entity stay available.
    _needs_online = True

    def __init__(self, coordinator: OrmoCoordinator, machine_id: str, key: str) -> None:
        super().__init__(coordinator)
        self.machine_id = machine_id
        self._attr_unique_id = f"{machine_id}_{key}"
        machine = self.machine or {}
        os_name = OS_NAMES.get(machine.get("os") or "", machine.get("os") or None)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, machine_id)},
            name=machine.get("name") or machine.get("hostname") or machine_id,
            manufacturer="Ormo",
            model=machine.get("platform") or os_name,
            sw_version=machine.get("agentVersion"),
            configuration_url=f"{coordinator.client.url}/machines/{machine_id}",
        )

    @property
    def machine(self) -> dict[str, Any] | None:
        """This machine's latest data, or None once it's gone from Ormo."""
        return self.coordinator.data.machines.get(self.machine_id)

    @property
    def online(self) -> bool:
        machine = self.machine
        return machine is not None and machine.get("status") == "online"

    @property
    def available(self) -> bool:
        if not super().available or self.machine is None:
            return False
        return self.online or not self._needs_online


def add_entities_as_machines_appear(
    coordinator: OrmoCoordinator,
    async_add_entities: Callable[[Iterable[Entity]], None],
    make: Callable[[str, dict[str, Any]], Iterable[tuple[str, Callable[[], Entity]]]],
) -> None:
    """Add each machine's entities now, and for machines (or disks) that appear later.

    `make` gives (key, factory) pairs for a machine; each key's entity is made only once.
    """
    known: set[str] = set()

    @callback
    def add_new() -> None:
        new: list[Entity] = []
        for machine_id, machine in coordinator.data.machines.items():
            for key, factory in make(machine_id, machine):
                if key not in known:
                    known.add(key)
                    new.append(factory())
        if new:
            async_add_entities(new)

    add_new()
    coordinator.config_entry.async_on_unload(coordinator.async_add_listener(add_new))
