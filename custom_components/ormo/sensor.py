"""Each Ormo machine's readings: CPU, memory, disks, network, temperature and more."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfDataRate,
    UnitOfInformation,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import OrmoConfigEntry, OrmoCoordinator
from .entity import OrmoMachineEntity, add_entities_as_machines_appear

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class OrmoSensorDescription(SensorEntityDescription):
    """A reading taken from a machine's data."""

    value_fn: Callable[[dict[str, Any]], StateType]
    # Only made for machines that report it (temperature and GPU aren't everywhere).
    exists_fn: Callable[[dict[str, Any]], bool] = lambda _machine: True


def _metric(name: str) -> Callable[[dict[str, Any]], StateType]:
    return lambda machine: (machine.get("metrics") or {}).get(name)


def _has_metric(name: str) -> Callable[[dict[str, Any]], bool]:
    return lambda machine: (machine.get("metrics") or {}).get(name) is not None


def _network_total(machine: dict[str, Any]) -> StateType:
    metrics = machine.get("metrics") or {}
    rx, tx = metrics.get("netRxBps"), metrics.get("netTxBps")
    if rx is None and tx is None:
        return None
    return (rx or 0) + (tx or 0)


SENSORS: tuple[OrmoSensorDescription, ...] = (
    OrmoSensorDescription(
        key="cpu",
        translation_key="cpu",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_metric("cpuPct"),
    ),
    OrmoSensorDescription(
        key="memory",
        translation_key="memory",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_metric("memPct"),
    ),
    OrmoSensorDescription(
        key="memory_used",
        translation_key="memory_used",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIBIBYTES,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_metric("memUsedBytes"),
    ),
    OrmoSensorDescription(
        key="temperature",
        translation_key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_metric("tempC"),
        exists_fn=_has_metric("tempC"),
    ),
    OrmoSensorDescription(
        key="gpu",
        translation_key="gpu",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_metric("gpuPct"),
        exists_fn=_has_metric("gpuPct"),
    ),
    OrmoSensorDescription(
        key="network",
        translation_key="network",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.BYTES_PER_SECOND,
        suggested_unit_of_measurement=UnitOfDataRate.MEGABYTES_PER_SECOND,
        suggested_display_precision=2,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_network_total,
    ),
    OrmoSensorDescription(
        key="network_in",
        translation_key="network_in",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.BYTES_PER_SECOND,
        suggested_unit_of_measurement=UnitOfDataRate.MEGABYTES_PER_SECOND,
        suggested_display_precision=2,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_metric("netRxBps"),
    ),
    OrmoSensorDescription(
        key="network_out",
        translation_key="network_out",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.BYTES_PER_SECOND,
        suggested_unit_of_measurement=UnitOfDataRate.MEGABYTES_PER_SECOND,
        suggested_display_precision=2,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_metric("netTxBps"),
    ),
    OrmoSensorDescription(
        key="uptime",
        translation_key="uptime",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.DAYS,
        suggested_display_precision=1,
        value_fn=_metric("uptimeSec"),
    ),
    OrmoSensorDescription(
        key="package_updates",
        translation_key="package_updates",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda machine: (machine.get("counts") or {}).get("updates"),
        exists_fn=lambda machine: (machine.get("counts") or {}).get("updates") is not None,
    ),
)

# Names people use for common mounts; anything else shows its mount path.
DISK_NAMES = {"/": "Disk", "/mnt/user": "Array", "/mnt/cache": "Cache"}


def disk_name(mount: str) -> str:
    """'Array', 'Cache', 'Disk' (the root disk), 'C:' or the mount path."""
    return DISK_NAMES.get(mount, mount)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OrmoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data

    def make(machine_id: str, machine: dict[str, Any]):
        for description in SENSORS:
            if description.exists_fn(machine):
                yield (
                    f"{machine_id}_{description.key}",
                    lambda d=description: OrmoSensor(coordinator, machine_id, d),
                )
        for disk in machine.get("disks") or []:
            mount = disk.get("mount")
            if mount:
                yield (
                    f"{machine_id}_disk_{mount}",
                    lambda m=mount: OrmoDiskSensor(coordinator, machine_id, m),
                )

    add_entities_as_machines_appear(coordinator, async_add_entities, make)


class OrmoSensor(OrmoMachineEntity, SensorEntity):
    """One of a machine's readings."""

    entity_description: OrmoSensorDescription

    def __init__(
        self, coordinator: OrmoCoordinator, machine_id: str, description: OrmoSensorDescription
    ) -> None:
        super().__init__(coordinator, machine_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        machine = self.machine
        return self.entity_description.value_fn(machine) if machine else None


class OrmoDiskSensor(OrmoMachineEntity, SensorEntity):
    """How full one of a machine's disks is, in percent."""

    _attr_translation_key = "disk_used"
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: OrmoCoordinator, machine_id: str, mount: str) -> None:
        super().__init__(coordinator, machine_id, f"disk_{mount}")
        self.mount = mount
        self._attr_translation_placeholders = {"disk": disk_name(mount)}

    @property
    def _disk(self) -> dict[str, Any] | None:
        for disk in (self.machine or {}).get("disks") or []:
            if disk.get("mount") == self.mount:
                return disk
        return None

    @property
    def available(self) -> bool:
        # A disk that's been hidden in Ormo, or unmounted, stops reporting.
        return super().available and self._disk is not None

    @property
    def native_value(self) -> StateType:
        disk = self._disk
        return disk.get("usedPct") if disk else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        disk = self._disk or {}
        return {
            "mount": self.mount,
            "used_bytes": disk.get("usedBytes"),
            "total_bytes": disk.get("totalBytes"),
            "file_system": disk.get("fsType"),
        }
