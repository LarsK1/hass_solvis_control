"""Helper file for various config modules.

Version: v2.1.3 # x-release-please-version
"""

from decimal import Decimal
import logging
import re

from modbus_connection import ModbusConnectionError, ModbusError, ModbusTcpParams
from scapy.all import ARP, Ether, srp

from custom_components.solvis_control.const import (
    CONF_HKR1_NAME,
    CONF_HKR2_NAME,
    CONF_HKR3_NAME,
    CONF_HOST,
    CONF_NAME,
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
    CONF_OPTION_13,
    CONF_UNKNOWN_SENSORS,
    CONF_SYSTEM_PRODUCTS,
    DATA_COORDINATOR,
    DERIVATIVE_SENSORS,
    DEVICE_VERSION,
    DOMAIN,
    MANUFACTURER,
    REGISTERS,
    SOLVIS_SYSTEM_PRODUCTS,
)
from homeassistant.components.modbus.connection import async_get_temporary_unit
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_registry import RegistryEntryDisabler
from homeassistant.helpers.entity_platform import AddEntitiesCallback

_LOGGER = logging.getLogger(__name__)

_PLATFORM_BY_INPUT_TYPE = {
    0: "sensor",
    1: "select",
    2: "number",
    3: "switch",
    4: "binary_sensor",
    5: "update",
}

_LEGACY_VACATION_BASES = {"hkr1": 2870, "hkr2": 3126, "hkr3": 3382}
_LEGACY_VACATION_OFFSETS = {
    "vacation_home_temp": 0,
    "vacation_home_duration": 1,
    "vacation_home_heating_start": 2,
    "vacation_home_heating_stop": 3,
    "vacation_away_temp": 10,
    "vacation_away_return_day": 11,
    "vacation_away_return_month": 12,
    "vacation_away_return_year": 13,
}


def generate_device_info(entry: ConfigEntry, host: str, name: str) -> DeviceInfo:
    """Generate device info."""
    _LOGGER.debug(f"Generating device info for {host}")
    _LOGGER.debug(f"Entry data: {entry.data}")

    device_version_str = entry.data.get(DEVICE_VERSION, "")
    try:
        device_version = int(device_version_str)
    except (ValueError, TypeError):
        device_version = None

    model = {
        1: "Solvis Control 3",
        2: "Solvis Control 2",
    }.get(device_version, "Solvis Control (unbekannt)")

    selected_products = entry.data.get(CONF_SYSTEM_PRODUCTS, [])
    if isinstance(selected_products, str):
        selected_products = [selected_products]
    product_names = [
        SOLVIS_SYSTEM_PRODUCTS[product]
        for product in selected_products
        if product in SOLVIS_SYSTEM_PRODUCTS
    ]
    if product_names:
        model = f"{model} ({', '.join(product_names)})"

    info = {
        "identifiers": {(DOMAIN, host)},
        "name": name,
        "manufacturer": MANUFACTURER,
        "model": model,
    }

    if "VERSIONSC" in entry.data:
        info["sw_version"] = entry.data["VERSIONSC"]
    if "VERSIONNBG" in entry.data:
        info["hw_version"] = entry.data["VERSIONNBG"]

    return DeviceInfo(**info)


async def fetch_modbus_value(
    hass: HomeAssistant,
    register,
    register_type,
    host: str,
    port: int,
    device_version: int = 0,
    datatype="INT16",
    order="big",
) -> int | list[int] | None:
    """Fetch one or multiple values from the Modbus device.
    If 'register' is an int, returns a single value.
    If 'register' is a list of ints, returns a list of values.
    """

    single = False
    if isinstance(register, int):
        single = True
        registers = [register]
    else:
        registers = register

    results = []

    async with async_get_temporary_unit(hass, ModbusTcpParams(host=host, port=port), unit_id=1) as unit:

        for reg in registers:
            if register_type == 1:
                data = await unit.read_input_registers(address=reg, count=1)
            else:
                data = await unit.read_holding_registers(address=reg, count=1)

            if not isinstance(data, list) or len(data) != 1 or type(data[0]) is not int or not 0 <= data[0] <= 0xFFFF:
                raise ModbusError(f"[fetch_modbus_value] Invalid response from Modbus for register {reg} at {host}:{port}")

            value = data[0] if data[0] < 0x8000 else data[0] - 0x10000
            results.append(value)

        return results[0] if single else results


conf_options_map = {
    1: CONF_OPTION_1,
    2: CONF_OPTION_2,
    3: CONF_OPTION_3,
    4: CONF_OPTION_4,
    5: CONF_OPTION_5,
    6: CONF_OPTION_6,
    7: CONF_OPTION_7,
    8: CONF_OPTION_8,
    9: CONF_OPTION_9,
    10: CONF_OPTION_10,
    11: CONF_OPTION_11,
    12: CONF_OPTION_12,
    13: CONF_OPTION_13,
}


conf_options_map_coordinator = {
    1: "option_hkr2",
    2: "option_hkr3",
    3: "option_solar",
    4: "option_heatpump",
    5: "option_heatmeter",
    6: "option_hkr1_room_temperature_sensor",
    7: "option_hkr1_write_temperature_sensor",
    8: "option_pv2heat",
    9: "option_hkr2_room_temperature_sensor",
    10: "option_hkr2_write_temperature_sensor",
    11: "option_hkr3_room_temperature_sensor",
    12: "option_hkr3_write_temperature_sensor",
    13: "storage_type",
}


def get_mac(ip):
    arp_request = ARP(pdst=ip)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")  # Broadcast-Adresse
    packet = ether / arp_request

    responses = srp(packet, timeout=3, verbose=0)
    if not responses or len(responses) == 0:
        return None

    result = responses[0]

    if not result or len(result) == 0 or len(result[0]) < 2 or result[0][1] is None:
        return None

    return result[0][1].hwsrc


async def remove_old_entities(
    hass: HomeAssistant,
    config_entry_id: str,
    active_entity_ids: set,
    platform: str | None = None,
) -> None:
    """Remove entities from the registry that are not in active_entity_ids."""

    entity_registry = er.async_get(hass)

    for entity_entry in tuple(entity_registry.entities.values()):
        if entity_entry.config_entry_id != config_entry_id:
            continue
        if platform is not None and getattr(entity_entry, "domain", platform) != platform:
            continue
        if entity_entry.unique_id in active_entity_ids:
            continue

        entity_registry.async_remove(entity_entry.entity_id)
        _LOGGER.debug(f"Removed old entity: {entity_entry.unique_id} (entity_id: {entity_entry.entity_id})")


def migrate_entity_registry(hass: HomeAssistant, config_entry: ConfigEntry) -> None:
    """Scope Solvis entity IDs to their config entry and migrate changed registers."""
    entity_registry = er.async_get(hass)
    entry_prefix = f"{config_entry.entry_id}_"

    legacy_ids = {
        (platform, generate_unique_id(register.address, register.supported_version, register.name)):
        f"{entry_prefix}{generate_unique_id(register.address, register.supported_version, register.name)}"
        for register in REGISTERS
        if (platform := _PLATFORM_BY_INPUT_TYPE.get(register.input_type)) is not None
    }

    for register in REGISTERS:
        platform = _PLATFORM_BY_INPUT_TYPE.get(register.input_type)
        if platform is None:
            continue

        register_unique_id = generate_unique_id(
            register.address,
            register.supported_version,
            register.name,
        )
        target_unique_id = f"{entry_prefix}{register_unique_id}"
        if (
            platform == "sensor"
            and register.supported_version == 1
            and not register.name.startswith("sc3_register_")
        ):
            old_raw_name = f"sc3_register_{register.address}"
            old_raw_unique_id = generate_unique_id(
                register.address,
                register.supported_version,
                old_raw_name,
            )
            legacy_ids[(platform, old_raw_unique_id)] = target_unique_id

        for circuit, base_address in _LEGACY_VACATION_BASES.items():
            prefix = f"{circuit}_"
            if not register.name.startswith(prefix):
                continue
            vacation_field = register.name.removeprefix(prefix)
            if vacation_field not in _LEGACY_VACATION_OFFSETS:
                continue

            old_address = base_address + _LEGACY_VACATION_OFFSETS[vacation_field]
            old_unique_id = generate_unique_id(
                old_address,
                register.supported_version,
                register.name,
            )
            legacy_ids[(platform, old_unique_id)] = target_unique_id

    for entity_entry in tuple(entity_registry.entities.values()):
        if entity_entry.config_entry_id != config_entry.entry_id or entity_entry.platform != DOMAIN:
            continue

        is_entry_scoped = entity_entry.unique_id.startswith(entry_prefix)
        legacy_unique_id = (
            entity_entry.unique_id.removeprefix(entry_prefix)
            if is_entry_scoped
            else entity_entry.unique_id
        )
        new_unique_id = legacy_ids.get((entity_entry.domain, legacy_unique_id))
        if new_unique_id is None and not is_entry_scoped and entity_entry.domain == "sensor":
            for name in DERIVATIVE_SENSORS:
                if legacy_unique_id.endswith(f"_{name}"):
                    new_unique_id = f"{entry_prefix}{name}"
                    break
        if new_unique_id is None or new_unique_id == entity_entry.unique_id:
            continue

        conflicting_entity_id = entity_registry.async_get_entity_id(
            entity_entry.domain,
            DOMAIN,
            new_unique_id,
        )
        if conflicting_entity_id and conflicting_entity_id != entity_entry.entity_id:
            _LOGGER.warning(
                "Cannot migrate %s to unique ID %s because it is already registered",
                entity_entry.entity_id,
                new_unique_id,
            )
            continue

        entity_registry.async_update_entity(
            entity_entry.entity_id,
            new_unique_id=new_unique_id,
        )

    if config_entry.data.get(CONF_UNKNOWN_SENSORS, False):
        eligible_raw_sensor_ids = {
            f"{entry_prefix}{generate_unique_id(register.address, register.supported_version, register.name)}"
            for register in REGISTERS
            if register.name.startswith("sc3_register_")
            and not should_skip_register(config_entry.data, register)
        }
        for entity_entry in tuple(entity_registry.entities.values()):
            if (
                entity_entry.config_entry_id == config_entry.entry_id
                and entity_entry.platform == DOMAIN
                and entity_entry.domain == "sensor"
                and entity_entry.unique_id in eligible_raw_sensor_ids
                and entity_entry.disabled_by == RegistryEntryDisabler.INTEGRATION
            ):
                entity_registry.async_update_entity(
                    entity_entry.entity_id,
                    disabled_by=None,
                )


def generate_unique_id(modbus_address: int, supported_version: int, name: str) -> str:
    """Generate a unique ID by cleaning the given name."""
    cleaned_name = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")
    if cleaned_name:
        return f"{modbus_address}_{supported_version}_{cleaned_name}"
    return f"{modbus_address}_{supported_version}"  # if name consists of special chars only


async def write_modbus_value(modbus, address: int, value: int) -> bool:
    """Write a value to a Modbus register."""

    _LOGGER.debug(f"[write_modbus_value] Using Modbus client: {modbus}")

    try:
        if not -32768 <= value <= 65535:
            raise ValueError(f"Value {value} is outside the 16-bit register range")
        await modbus.write_register(address, value & 0xFFFF)
        _LOGGER.debug(f"[write_modbus_value] Successfully wrote value {value} to register {address}")
        return True

    except ModbusConnectionError as e:
        _LOGGER.error(f"[write_modbus_value] Modbus connection error: {e}")
        return False
    except ModbusError as e:
        _LOGGER.error(f"[write_modbus_value] Modbus error: {e}")
        return False
    except Exception as e:
        _LOGGER.error(f"[write_modbus_value] Unexpected error: {e}")
        return False


def process_coordinator_data(coordinator_data: dict, response_key: str):
    """Process data from the coordinator for a given response key.

    Returns a tuple (available, value, extra_state_attributes):
    - available: Boolean indicating if data is valid.
    - value: The raw value from the coordinator.
    - extra_state_attributes: Additional attributes (e.g. raw_value).

    If the data is not valid, available is False.
    If response_key is not present, None is returned.
    """
    if coordinator_data is None:
        _LOGGER.warning("Data from coordinator is None. Skipping update")
        return False, None, {}

    if not isinstance(coordinator_data, dict):
        _LOGGER.warning("Invalid data from coordinator")
        return False, None, {}

    if response_key not in coordinator_data:
        _LOGGER.debug(f"[{response_key}] Skipping update: no data available in coordinator. Skipped update!?")
        return None, None, {}

    response_data = coordinator_data.get(response_key)

    if response_data is None:
        _LOGGER.warning(f"[{response_key}] No data available: response data is None.")
        return False, None, {}

    if not isinstance(response_data, (int, float, Decimal)) or isinstance(response_data, complex):  # complex numbers are not valid
        _LOGGER.warning(f"[{response_key}] Invalid response data type from coordinator: {response_data} has type {type(response_data)}")
        return False, None, {}

    if response_data == -300:
        _LOGGER.warning(f"[{response_key}] The coordinator failed to fetch data.")
        return False, None, {}

    extra_state_attributes = {"raw_value": response_data}

    return True, response_data, extra_state_attributes


def should_skip_register(entry_data: dict, register) -> bool:
    """Determine whether a register should be skipped based on products, config options, and version.
    Returns True, if the register should be skipped, else False.
    """
    if register.name.startswith("sc3_register_") and not entry_data.get(CONF_UNKNOWN_SENSORS, False):
        return True
    is_sc2 = entry_data.get(DEVICE_VERSION) in (2, "2")
    required_products = () if is_sc2 else getattr(register, "required_products", ())
    required_product_groups = () if is_sc2 else getattr(register, "required_product_groups", ())
    if required_products:
        selected_products = entry_data.get(CONF_SYSTEM_PRODUCTS, [])
        if isinstance(selected_products, str):
            selected_products = [selected_products]
        selected_products = selected_products or []
        if not any(product in selected_products for product in required_products):
            _LOGGER.debug(
                "[%s | %s] Skipping register because none of the required products are selected: %s",
                register.name,
                register.address,
                required_products,
            )
            return True
    else:
        selected_products = entry_data.get(CONF_SYSTEM_PRODUCTS, [])
        if isinstance(selected_products, str):
            selected_products = [selected_products]
        selected_products = selected_products or []

    if required_product_groups and not all(
        any(product in selected_products for product in group)
        for group in required_product_groups
    ):
        _LOGGER.debug(
            "[%s | %s] Skipping register because not all required product groups are selected: %s",
            register.name,
            register.address,
            required_product_groups,
        )
        return True

    # check config-options
    if isinstance(register.conf_option, tuple):  # tuple
        if not all(entry_data.get(conf_options_map[option]) for option in register.conf_option):
            _LOGGER.debug(f"[{register.name} | {register.address}] Skipping register because not all conf_options are enabled: {register.conf_option}")
            return True

    elif register.conf_option == 0:
        _LOGGER.debug(f"[{register.name} | {register.address}] conf_option {register.conf_option} allows processing. Continuing...")
    elif not entry_data.get(conf_options_map.get(register.conf_option)):
        _LOGGER.debug(f"[{register.name} | {register.address}] Skipping register because conf_option {register.conf_option} is not enabled.")
        return True

    # check supported version
    device_version_str = entry_data.get(DEVICE_VERSION, "")
    _LOGGER.debug(f"[{register.name} | {register.address}] Register version: {register.supported_version} / Device version: {device_version_str}")
    try:
        device_version = int(device_version_str)
    except (ValueError, TypeError):
        device_version = None

    if device_version == 1 and int(register.supported_version) == 2:
        _LOGGER.debug(f"[{register.name} | {register.address}] Skipping SC2 entity for SC3 device.")
        return True

    if device_version == 2 and int(register.supported_version) == 1:
        _LOGGER.debug(f"[{register.name} | {register.address}] Skipping SC3 entity for SC2 device.")
        return True

    return False


async def async_setup_solvis_entities(
    hass,
    entry,
    async_add_entities: AddEntitiesCallback,
    entity_cls,
    input_type: int,
    additional_active_entity_ids: set[str] | None = None,
):
    coordinator = hass.data[DOMAIN][entry.entry_id][DATA_COORDINATOR]
    host = entry.data.get(CONF_HOST)
    name = entry.data.get(CONF_NAME)

    if host is None:
        _LOGGER.error("Device has no address")
        return

    device_info = generate_device_info(entry, host, name)

    hkr1_name = entry.data.get(CONF_HKR1_NAME)
    hkr2_name = entry.data.get(CONF_HKR2_NAME)
    hkr3_name = entry.data.get(CONF_HKR3_NAME)

    entities = []
    active_entity_ids = set()

    for register in REGISTERS:
        if register.input_type != input_type:
            continue

        if should_skip_register(entry.data, register):
            continue

        kwargs = {
            "coordinator": coordinator,
            "device_info": device_info,
            "host": host,
            "name": register.name,
            "enabled_by_default": register.enabled_by_default
            or (
                register.name.startswith("sc3_register_")
                and entry.data.get(CONF_UNKNOWN_SENSORS, False)
            ),
            "modbus_address": register.address,
            "data_processing": register.data_processing,
            "poll_rate": register.poll_rate,
            "supported_version": register.supported_version,
            "hkr1_name": hkr1_name,
            "hkr2_name": hkr2_name,
            "hkr3_name": hkr3_name,
        }

        if entity_cls.__name__ == "SolvisSelect":
            kwargs["options"] = register.options

        if entity_cls.__name__ == "SolvisSensor":
            kwargs["unit_of_measurement"] = register.unit
            kwargs["device_class"] = register.device_class
            kwargs["state_class"] = register.state_class
            kwargs["entity_category"] = register.entity_category
            kwargs["suggested_precision"] = register.suggested_precision

        if entity_cls.__name__ == "SolvisNumber":
            kwargs["unit_of_measurement"] = register.unit
            kwargs["device_class"] = register.device_class
            kwargs["state_class"] = register.state_class
            kwargs["range_data"] = register.range_data
            kwargs["step_size"] = register.step_size
            kwargs["multiplier"] = register.multiplier

        if entity_cls.__name__ == "SolvisBinarySensor":
            kwargs["device_class"] = register.device_class
            kwargs["state_class"] = register.state_class
            kwargs["entity_category"] = register.entity_category

        entity = entity_cls(**kwargs)
        entities.append(entity)
        active_entity_ids.add(entity.unique_id)
        _LOGGER.debug(f"Erstellte unique_id: {entity.unique_id}")

    if additional_active_entity_ids:
        active_entity_ids.update(additional_active_entity_ids)

    try:
        await remove_old_entities(
            hass,
            entry.entry_id,
            active_entity_ids,
            _PLATFORM_BY_INPUT_TYPE.get(input_type),
        )
    except Exception as e:
        _LOGGER.error(f"Error removing old entities: {e}", exc_info=True)

    async_add_entities(entities)
    _LOGGER.info(f"Successfully added {len(entities)} entities")
