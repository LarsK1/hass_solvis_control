"""Solvis Modbus Data Coordinator.

Version: v2.1.3 # x-release-please-version
"""

import asyncio
from datetime import timedelta
import logging
import re
import struct

from modbus_connection import (
    IllegalDataAddressError,
    ModbusConnectionError,
    ModbusError,
    ModbusTimeoutError,
)

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_HOST,
    CONF_OPTION_1,
    CONF_OPTION_2,
    CONF_OPTION_3,
    CONF_OPTION_4,
    CONF_OPTION_5,
    CONF_OPTION_6,
    CONF_OPTION_7,
    CONF_OPTION_8,
    CONF_OPTION_9,
    CONF_OPTION_10,
    CONF_OPTION_11,
    CONF_OPTION_12,
    CONF_UNKNOWN_SENSORS,
    CONF_PORT,
    DEVICE_VERSION,
    DOMAIN,
    POLL_RATE_DEFAULT,
    POLL_RATE_HIGH,
    POLL_RATE_SLOW,
    REGISTERS,
)
from .utils.helpers import generate_unique_id, should_skip_register

_LOGGER = logging.getLogger(__name__)


def _parse_version_parts(version: str | None) -> tuple[int, ...]:
    """Parse a dotted version string into comparable integer parts."""
    if not version:
        return ()
    return tuple(int(part) for part in re.findall(r"\d+", version))


class SolvisModbusCoordinator(DataUpdateCoordinator):
    """Coordinates data updates from a Solvis device via Modbus."""

    def __init__(self, hass, entry):
        """Initializes the Solvis Modbus data coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=entry.data.get(POLL_RATE_HIGH)),
        )
        self.config_entry = entry  # !
        self.host = entry.data.get(CONF_HOST)
        self.port = entry.data.get(CONF_PORT)
        self.option_hkr2 = entry.data.get(CONF_OPTION_1)
        self.option_hkr3 = entry.data.get(CONF_OPTION_2)
        self.option_solar = entry.data.get(CONF_OPTION_3)
        self.option_heatpump = entry.data.get(CONF_OPTION_4)
        self.option_heatmeter = entry.data.get(CONF_OPTION_5)
        self.option_hkr1_room_temperature_sensor = entry.data.get(CONF_OPTION_6)
        self.option_hkr1_write_temperature_sensor = entry.data.get(CONF_OPTION_7)
        self.option_pv2heat = entry.data.get(CONF_OPTION_8)
        self.option_hkr2_room_temperature_sensor = entry.data.get(CONF_OPTION_9)
        self.option_hkr2_write_temperature_sensor = entry.data.get(CONF_OPTION_10)
        self.option_hkr3_room_temperature_sensor = entry.data.get(CONF_OPTION_11)
        self.option_hkr3_write_temperature_sensor = entry.data.get(CONF_OPTION_12)
        self.supported_version = entry.data.get(DEVICE_VERSION)
        self.poll_rate_default = entry.data.get(POLL_RATE_DEFAULT)
        self.poll_rate_slow = entry.data.get(POLL_RATE_SLOW)
        self.poll_rate_high = entry.data.get(POLL_RATE_HIGH)

        _LOGGER.debug("Creating Modbus client")
        self.modbus = entry.runtime_data["modbus"]

    def _should_skip_known_missing_register(self, register) -> bool:
        """Skip registers that are known to be missing on specific firmware versions."""
        firmware_version = self.config_entry.data.get("VERSIONSC")

        if int(self.supported_version) == 1 and register.name == "analog_out_o6" and register.address == 33299 and _parse_version_parts(firmware_version) >= (3, 25, 0):
            _LOGGER.warning(
                "[%s | %s] Skipping register: known to be unavailable on SC3 firmware %s",
                register.name,
                register.address,
                firmware_version,
            )
            return True

        return False

    def _calculate_warm_water_power(self, latest_data: dict[str, float]) -> float | None:
        """Calculate warm water power from flow rate and temperatures."""
        warm_water_temp = latest_data.get("warm_water_temp_s2")
        cold_water_temp = latest_data.get("cold_water_temp_s15")
        volume_flow = latest_data.get("warm_water_volume_flow_s18")

        if any(value in (None, -300) for value in (warm_water_temp, cold_water_temp, volume_flow)):
            return None

        delta_temp = max(warm_water_temp - cold_water_temp, 0)
        return round(volume_flow * 4.186 * delta_temp / 60, 2)

    async def _async_read_register(self, register):
        """Read a register, retrying only transient connection failures."""
        read = self.modbus.read_input_registers if register.register == 1 else self.modbus.read_holding_registers
        retries = 3 if int(self.supported_version) == 2 else 1
        for attempt in range(retries):
            try:
                return await read(address=register.address, count=1)
            except (ModbusConnectionError, ModbusTimeoutError):
                _LOGGER.debug("[%s | %s] Retrying read after connection error (%s/%s)", register.name, register.address, attempt + 1, retries)
        return await read(address=register.address, count=1)

    async def _async_update_data(self):
        """Fetches and processes data from the Solvis device."""

        _LOGGER.debug("Polling data...")
        parsed_data = {}

        # Preserve the SC2 pre-poll timing without resetting the shared connection.
        if int(self.supported_version) == 2:
            await asyncio.sleep(0.1)
            await asyncio.sleep(0.1)

        entity_registry = er.async_get(self.hass)
        registered_entities = {
            entity.unique_id: entity for entity in entity_registry.entities.values()
        }

        for register in REGISTERS:
            _LOGGER.debug(f"[{register.name} | {register.address}] Checking...")

            # skip by config or device version
            if should_skip_register(self.config_entry.data, register):
                _LOGGER.debug(f"[{register.name} | {register.address}] Skipping register based on configuration and device version.")
                continue

            if self._should_skip_known_missing_register(register):
                parsed_data[register.name] = -300
                continue

            # Calculation for passing entites, which are in SLOW_POLL_GROUP or STANDARD_POLL_GROUP
            if register.poll_rate == 1:  # SLOW_POLL_GROUP
                if register.poll_time > 0:
                    register.poll_time -= self.poll_rate_high  # formerly: self.poll_rate_default
                    _LOGGER.debug(f"[{register.name} | {register.address}] Skipping entity due to slow poll rate. Remaining time: {register.poll_time}s")
                    continue
                # register.poll_time <= 0:
                register.poll_time = self.poll_rate_slow

            elif register.poll_rate == 0:  # DEFAULT_POLL_GROUP
                if register.poll_time > 0:
                    register.poll_time -= self.poll_rate_high
                    _LOGGER.debug(f"[{register.name} | {register.address}] Skipping entity due to standard poll rate. Remaining time: {register.poll_time}s")
                    continue
                # if register.poll_time <= 0:
                register.poll_time = self.poll_rate_default

            unique_id = generate_unique_id(
                register.address, register.supported_version, register.name
            )
            if self.config_entry.entry_id:
                unique_id = f"{self.config_entry.entry_id}_{unique_id}"
            entity_entry = registered_entities.get(unique_id)

            enabled_by_default = getattr(register, "enabled_by_default", True) or (
                register.name.startswith("sc3_register_")
                and self.config_entry.data.get(CONF_UNKNOWN_SENSORS, False)
            )
            if not enabled_by_default and entity_entry is None:
                _LOGGER.debug(
                    "[%s | %s] Skipping entity disabled by default",
                    register.name,
                    register.address,
                )
                continue

            # skip disabled entities
            if entity_entry and entity_entry.disabled:
                _LOGGER.debug(f"[{register.name} | {register.address}] Skipping disabled entity")
                continue

            # READ
            try:
                result = await self._async_read_register(register)
            except IllegalDataAddressError:
                _LOGGER.warning(f"[{register.name} | {register.address}] Register unavailable on device, skipping read")
                parsed_data[register.name] = -300
                continue
            except ModbusError as err:
                _LOGGER.error(f"[{register.name} | {register.address}] Exception during read: {err} - skipping read")
                raise UpdateFailed(f"[{register.name} | {register.address}] Exception during read") from err

            if not isinstance(result, list) or len(result) != 1:
                _LOGGER.error(f"[{register.name} | {register.address}] Invalid Modbus response: {result}")
                raise UpdateFailed(f"[{register.name} | {register.address}] Invalid Modbus response")

            # slow down on SC2-devices
            if int(self.supported_version) == 2:
                _LOGGER.debug(f"[{register.name} | {register.address}] Sleep after read (SC2)")
                await asyncio.sleep(0.3)

            # conversion
            try:
                raw = struct.pack(">H", result[0])
                data_from_register = (
                    result[0]
                    if getattr(register, "raw_unsigned", False)
                    else struct.unpack(
                        "<h" if register.byte_swap == 1 else ">h", raw
                    )[0]
                )

                _LOGGER.debug(
                    "[%s | %s] Raw value: %s",
                    register.name,
                    register.address,
                    data_from_register,
                )

                precision = max(2, getattr(register, "suggested_precision", 0) or 0)
                value = round(data_from_register * register.multiplier, precision)
                parsed_data[register.name] = abs(value) if register.absolute_value else value

            except (struct.error, TypeError, ValueError) as err:
                _LOGGER.error(f"[{register.name} | {register.address}] Data conversion error: {err}")
                parsed_data[register.name] = -300
                raise UpdateFailed(f"[{register.name} | {register.address}] Data conversion error") from err

        latest_data = {}
        if isinstance(self.data, dict):
            latest_data.update(self.data)
        latest_data.update(parsed_data)

        # Only override warm_water_power on SC3 devices where the register/sensor exists.
        if int(self.supported_version) == 1 and "warm_water_power" in latest_data:
            calculated_warm_water_power = self._calculate_warm_water_power(latest_data)
            if calculated_warm_water_power is not None:
                parsed_data["warm_water_power"] = calculated_warm_water_power

        _LOGGER.debug(f"Returned data: {parsed_data}")

        return parsed_data
