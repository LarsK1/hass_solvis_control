"""Tests for Solvis Control Helpers.

Version: v2.1.0 # x-release-please-version
"""

import asyncio
import json
from pathlib import Path
import re
from unittest.mock import AsyncMock, MagicMock, call

from modbus_connection import ModbusConnectionError, ModbusError, ModbusTcpParams
import pytest

from custom_components.solvis_control.const import (
    CONF_OPTION_1,
    CONF_OPTION_2,
    CONF_OPTION_3,
    CONF_OPTION_4,
    CONF_OPTION_8,
    CONF_HOST,
    CONF_NAME,
    CONF_SYSTEM_PRODUCTS,
    CONF_UNKNOWN_SENSORS,
    DATA_COORDINATOR,
    DEVICE_VERSION,
    DOMAIN,
    MANUFACTURER,
    REGISTERS,
    SOLVIS_BURNER_PRODUCTS,
    SOLVIS_HEATPUMP_PRODUCTS,
    SOLVIS_SOLAR_PRODUCTS,
    _SC3_BURNER_SENSOR_FIELDS,
    _SC3_HEATPUMP_SENSOR_FIELDS,
    _SC3_SOLID_FUEL_SENSOR_FIELDS,
    _sc3_component_required_product_groups,
    _sc3_raw_register_required_products,
)
from custom_components.solvis_control.sensor import SolvisSensor
from custom_components.solvis_control.utils import helpers
from homeassistant.components.modbus import connection
from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_registry import RegistryEntryDisabler
from tests.dummies import (
    DummyConfigEntry,
    DummyEntity,
    DummyEntityRegistry,
    DummyRegister,
    DummyResponseObj,
)

# # # Tests for generate_device_info # # #


def test_generate_device_info():
    data = {
        DEVICE_VERSION: 1,
        "VERSIONSC": "1.0.1",
        "VERSIONNBG": "1.0",
    }
    entry = DummyConfigEntry(data)
    host = "192.168.1.100"
    name = "TestDevice"
    info = helpers.generate_device_info(entry, host, name)

    assert info == DeviceInfo(
        identifiers={(DOMAIN, host)},
        name=name,
        manufacturer=MANUFACTURER,
        model="Solvis Control 3",
        sw_version="1.0.1",
        hw_version="1.0",
    )


def test_generate_device_info_includes_selected_solvis_products():
    entry = DummyConfigEntry(
        {
            DEVICE_VERSION: 1,
            CONF_SYSTEM_PRODUCTS: ["solvis_leo", "solvis_tim"],
        }
    )

    info = helpers.generate_device_info(entry, "192.168.1.100", "TestDevice")

    model = info["model"] if isinstance(info, dict) else info.model
    assert model == "Solvis Control 3 (SolvisLeo, SolvisTim 3 kW)"


def test_generate_device_info_accepts_single_selected_product():
    entry = DummyConfigEntry(
        {
            DEVICE_VERSION: 1,
            CONF_SYSTEM_PRODUCTS: "solvis_leo",
        }
    )

    info = helpers.generate_device_info(entry, "192.168.1.100", "TestDevice")

    model = info["model"] if isinstance(info, dict) else info.model
    assert model == "Solvis Control 3 (SolvisLeo)"


def test_generate_device_info_invalid_version():
    data = {
        DEVICE_VERSION: "invalid",
        "VERSIONSC": "1.0.1",
        "VERSIONNBG": "1.0",
    }
    entry = DummyConfigEntry(data)
    host = "192.168.1.100"
    name = "TestDevice"
    info = helpers.generate_device_info(entry, host, name)

    assert info == DeviceInfo(
        identifiers={(DOMAIN, host)},
        name=name,
        manufacturer=MANUFACTURER,
        model="Solvis Control (unbekannt)",
        sw_version="1.0.1",
        hw_version="1.0",
    )


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({DEVICE_VERSION: "2"}, {}),
        ({DEVICE_VERSION: "2", "VERSIONSC": "2.0"}, {"sw_version": "2.0"}),
        ({DEVICE_VERSION: "2", "VERSIONNBG": "3.0"}, {"hw_version": "3.0"}),
    ],
)
def test_generate_device_info_optional_versions(data, expected):
    info = helpers.generate_device_info(DummyConfigEntry(data), "192.168.1.100", "TestDevice")

    assert info == DeviceInfo(
        identifiers={(DOMAIN, "192.168.1.100")},
        name="TestDevice",
        manufacturer=MANUFACTURER,
        model="Solvis Control 2",
        **expected,
    )


# # # Tests for fetch_modbus_value # # #


@pytest.fixture
def temporary_unit(monkeypatch):
    unit = MagicMock()
    unit.read_input_registers = AsyncMock(return_value=[123])
    unit.read_holding_registers = AsyncMock(return_value=[456])
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=unit)
    context.__aexit__ = AsyncMock(return_value=False)
    get_unit = MagicMock(return_value=context)
    monkeypatch.setattr(helpers, "async_get_temporary_unit", get_unit, raising=False)
    return unit, context, get_unit


@pytest.mark.asyncio
@pytest.mark.parametrize("device_version", [0, 1, 2])
async def test_fetch_modbus_value_success(hass, temporary_unit, device_version):
    unit, context, get_unit = temporary_unit
    result = await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 1502, device_version=device_version)

    assert result == 123
    get_unit.assert_called_once_with(hass, ModbusTcpParams(host="127.0.0.1", port=1502), unit_id=1)
    context.__aenter__.assert_awaited_once_with()
    context.__aexit__.assert_awaited_once_with(None, None, None)
    unit.read_input_registers.assert_awaited_once_with(address=10, count=1)
    unit.read_holding_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_fetch_modbus_value_holding_registers(hass, temporary_unit):
    unit, context, _ = temporary_unit
    assert await helpers.fetch_modbus_value(hass, 20, 0, "127.0.0.1", 502) == 456
    unit.read_holding_registers.assert_awaited_once_with(address=20, count=1)
    unit.read_input_registers.assert_not_awaited()
    context.__aexit__.assert_awaited_once_with(None, None, None)


@pytest.mark.asyncio
async def test_fetch_modbus_value_list_signed(hass, temporary_unit):
    unit, context, _ = temporary_unit
    unit.read_input_registers.side_effect = [[0], [32767], [32768], [65535]]
    assert await helpers.fetch_modbus_value(hass, [1, 2, 3, 4], 1, "127.0.0.1", 502) == [0, 32767, -32768, -1]
    assert unit.read_input_registers.await_args_list == [call(address=n, count=1) for n in (1, 2, 3, 4)]
    context.__aexit__.assert_awaited_once_with(None, None, None)


@pytest.mark.asyncio
@pytest.mark.parametrize("response", [None, [], [1, 2], "invalid", [-1], [65536], ["1"]])
async def test_fetch_modbus_value_invalid_response(hass, temporary_unit, response):
    unit, context, _ = temporary_unit
    unit.read_input_registers.return_value = response
    with pytest.raises(ModbusError, match="Invalid response from Modbus for register 5") as excinfo:
        await helpers.fetch_modbus_value(hass, 5, 1, "127.0.0.1", 502)
    assert context.__aexit__.await_args.args[:2] == (ModbusError, excinfo.value)


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [ModbusConnectionError("connection failed"), ModbusError("read failed")])
async def test_fetch_modbus_value_read_exception(hass, temporary_unit, error):
    unit, context, _ = temporary_unit
    unit.read_input_registers.side_effect = error
    with pytest.raises(type(error), match=str(error)) as excinfo:
        await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502)
    assert excinfo.value is error
    assert context.__aexit__.await_args.args[:2] == (type(error), error)


@pytest.mark.asyncio
async def test_fetch_modbus_value_acquire_exception(hass, temporary_unit):
    unit, context, _ = temporary_unit
    context.__aenter__.side_effect = ModbusConnectionError("connection failed")
    with pytest.raises(ModbusConnectionError, match="connection failed"):
        await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502)
    unit.read_input_registers.assert_not_awaited()
    context.__aexit__.assert_not_awaited()


@pytest.mark.asyncio
async def test_fetch_modbus_value_keeps_shared_connection(hass, monkeypatch):
    unit = MagicMock()
    unit.read_input_registers = AsyncMock(return_value=[65535])
    shared = MagicMock()
    shared.for_unit.return_value = unit
    shared.close = AsyncMock()
    factory = MagicMock(return_value=shared)
    monkeypatch.setattr(connection, "ModbusConnection", factory)
    entry = MagicMock(entry_id="test-entry")
    params = ModbusTcpParams(host="127.0.0.1", port=502)
    connection.async_get_unit(hass, entry, params, unit_id=1)

    assert await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502, device_version=2) == -1
    factory.assert_called_once_with(params)
    shared.close.assert_not_awaited()
    await entry.async_on_unload.call_args.args[0]()
    shared.close.assert_awaited_once_with()


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [None, ModbusConnectionError("connection failed")])
async def test_fetch_modbus_value_releases_temporary_connection(hass, monkeypatch, error):
    unit = MagicMock()
    unit.read_input_registers = AsyncMock(return_value=[1], side_effect=error)
    shared = MagicMock()
    shared.for_unit.return_value = unit
    shared.close = AsyncMock()
    monkeypatch.setattr(connection, "ModbusConnection", MagicMock(return_value=shared))

    if error is None:
        assert await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502) == 1
    else:
        with pytest.raises(ModbusConnectionError, match="connection failed"):
            await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502)
    shared.close.assert_awaited_once_with()


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_modbus", [{"10": [65535]}], indirect=True)
async def test_mock_modbus_temporary_unit(hass, mock_modbus):
    assert await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502) == -1
    mock_modbus.read_input_registers.assert_awaited_once_with(address=10, count=1)


@pytest.mark.asyncio
@pytest.mark.parametrize(("mock_modbus", "error"), [({"fail_connect": True}, ModbusConnectionError), ({"fail_read": True}, ModbusError)], indirect=["mock_modbus"])
async def test_mock_modbus_errors(hass, mock_modbus, error):
    with pytest.raises(error):
        await helpers.fetch_modbus_value(hass, 10, 1, "127.0.0.1", 502)


# # # Tests for get_mac # # #


def test_get_mac_success(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [((None, DummyResponseObj("AA:BB:CC:DD:EE:FF")),)])
    mac = helpers.get_mac("192.168.1.1")

    assert mac == "AA:BB:CC:DD:EE:FF"


def test_get_mac_no_response(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [])
    mac = helpers.get_mac("192.168.1.1")

    assert mac is None


def test_get_mac_empty_responses(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [])
    mac = helpers.get_mac("192.168.1.1")

    assert mac is None


def test_get_mac_empty_result(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [[]])
    mac = helpers.get_mac("192.168.1.1")

    assert mac is None


def test_get_mac_insufficient_length(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [[("dummy",)]])
    mac = helpers.get_mac("192.168.1.1")

    assert mac is None


def test_get_mac_second_none(monkeypatch):
    monkeypatch.setattr(helpers, "srp", lambda packet, timeout, verbose: [[("dummy", None)]])
    mac = helpers.get_mac("192.168.1.1")

    assert mac is None


# # # Tests for remove_old_entities # # #


def test_remove_old_entities(monkeypatch):
    ent1 = DummyEntity("unique_1", "entity.one", "dummy_entry")
    ent2 = DummyEntity("unique_2", "entity.two", "dummy_entry")
    registry = DummyEntityRegistry({"entity.one": ent1, "entity.two": ent2})

    monkeypatch.setattr(helpers, "er", type("DummyER", (), {"async_get": lambda hass: registry}))

    asyncio.run(helpers.remove_old_entities(hass=None, config_entry_id="dummy_entry", active_entity_ids={"unique_1"}))

    assert "entity.one" in registry.entities
    assert "entity.two" not in registry.entities


def test_remove_old_entities_only_removes_current_platform(monkeypatch):
    sensor = MagicMock(
        unique_id="old_sensor",
        entity_id="sensor.old_sensor",
        config_entry_id="current_entry",
        domain="sensor",
    )
    switch = MagicMock(
        unique_id="valid_switch",
        entity_id="switch.valid_switch",
        config_entry_id="current_entry",
        domain="switch",
    )
    other_entry = MagicMock(
        unique_id="other_sensor",
        entity_id="sensor.other_sensor",
        config_entry_id="other_entry",
        domain="sensor",
    )
    registry = DummyEntityRegistry(
        {
            sensor.entity_id: sensor,
            switch.entity_id: switch,
            other_entry.entity_id: other_entry,
        }
    )
    registry.async_remove = MagicMock(side_effect=lambda entity_id: registry.entities.pop(entity_id, None))
    monkeypatch.setattr(helpers, "er", type("DummyER", (), {"async_get": lambda hass: registry}))

    asyncio.run(
        helpers.remove_old_entities(
            hass=None,
            config_entry_id="current_entry",
            active_entity_ids=set(),
            platform="sensor",
        )
    )

    assert "sensor.old_sensor" not in registry.entities
    assert "switch.valid_switch" in registry.entities
    assert "sensor.other_sensor" in registry.entities
    registry.async_remove.assert_called_once_with("sensor.old_sensor")


@pytest.mark.asyncio
async def test_migrate_entity_registry_preserves_entry_entities_and_user_settings(hass):
    """Legacy and host-based IDs migrate without changing user registry settings."""
    config_entries = []
    for entry_id in ("current_entry", "other_entry"):
        entry = ConfigEntry(
            version=1,
            minor_version=0,
            domain=DOMAIN,
            title=entry_id,
            data={},
            source=SOURCE_IGNORE,
            entry_id=entry_id,
            unique_id=entry_id,
            options={},
            discovery_keys={},
            subentries_data={},
        )
        await hass.config_entries.async_add(entry)
        config_entries.append(entry)

    current_entry, other_entry = config_entries
    register = next(register for register in REGISTERS if register.name == "warm_water_buffer_temp_s1")
    legacy_unique_id = helpers.generate_unique_id(
        register.address,
        register.supported_version,
        register.name,
    )
    registry = er.async_get(hass)
    register_entity = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        legacy_unique_id,
        config_entry=current_entry,
        original_name=register.name,
    )
    register_entity = registry.async_update_entity(
        register_entity.entity_id,
        name="User renamed sensor",
        disabled_by=RegistryEntryDisabler.USER,
    )
    derivative_entity = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        "192.0.2.10_stored_energy_12",
        config_entry=current_entry,
        original_name="Stored Energy",
    )
    other_entity = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"other_entry_{legacy_unique_id}",
        config_entry=other_entry,
        original_name=register.name,
    )

    original_register_entity_id = register_entity.entity_id
    original_derivative_entity_id = derivative_entity.entity_id

    helpers.migrate_entity_registry(hass, current_entry)
    helpers.migrate_entity_registry(hass, current_entry)

    migrated_register = registry.async_get_entity_id(
        "sensor",
        DOMAIN,
        f"current_entry_{legacy_unique_id}",
    )
    migrated_derivative = registry.async_get_entity_id(
        "sensor",
        DOMAIN,
        "current_entry_stored_energy_12",
    )
    assert migrated_register == original_register_entity_id
    assert migrated_derivative == original_derivative_entity_id
    assert registry.async_get(migrated_register).name == "User renamed sensor"
    assert registry.async_get(migrated_register).disabled_by == RegistryEntryDisabler.USER
    assert registry.async_get_entity_id("sensor", DOMAIN, legacy_unique_id) is None
    assert registry.async_get_entity_id("sensor", DOMAIN, other_entity.unique_id) == other_entity.entity_id


@pytest.mark.asyncio
async def test_migrate_entity_registry_skips_unknown_and_conflicting_ids(hass):
    entries = []
    for entry_id in ("current_entry", "other_entry"):
        entry = ConfigEntry(
            version=1,
            minor_version=0,
            domain=DOMAIN,
            title=entry_id,
            data={},
            source=SOURCE_IGNORE,
            entry_id=entry_id,
            unique_id=entry_id,
            options={},
            discovery_keys={},
            subentries_data={},
        )
        await hass.config_entries.async_add(entry)
        entries.append(entry)

    current_entry, other_entry = entries
    register = next(register for register in REGISTERS if register.name == "warm_water_buffer_temp_s1")
    legacy_unique_id = helpers.generate_unique_id(
        register.address,
        register.supported_version,
        register.name,
    )
    target_unique_id = f"current_entry_{legacy_unique_id}"
    registry = er.async_get(hass)
    legacy_entity = registry.async_get_or_create(
        "sensor", DOMAIN, legacy_unique_id, config_entry=current_entry
    )
    conflict = registry.async_get_or_create(
        "sensor", DOMAIN, target_unique_id, config_entry=other_entry
    )
    unknown_entity = registry.async_get_or_create(
        "sensor", DOMAIN, "legacy_unrecognized_sensor", config_entry=current_entry
    )

    helpers.migrate_entity_registry(hass, current_entry)

    assert registry.async_get(legacy_entity.entity_id).unique_id == legacy_unique_id
    assert registry.async_get(conflict.entity_id).unique_id == target_unique_id
    assert registry.async_get(unknown_entity.entity_id).unique_id == "legacy_unrecognized_sensor"


@pytest.mark.asyncio
async def test_migrate_entity_registry_preserves_corrected_vacation_entities(hass):
    """Corrected vacation addresses keep existing entity IDs and registry settings."""
    config_entry = ConfigEntry(
        version=3,
        minor_version=0,
        domain=DOMAIN,
        title="Vacation migration",
        data={},
        source=SOURCE_IGNORE,
        entry_id="vacation_entry",
        unique_id="vacation_entry",
        options={},
        discovery_keys={},
        subentries_data={},
    )
    await hass.config_entries.async_add(config_entry)

    legacy_bases = {"hkr1": 2870, "hkr2": 3126, "hkr3": 3382}
    legacy_offsets = {
        "vacation_home_temp": 0,
        "vacation_home_duration": 1,
        "vacation_home_heating_start": 2,
        "vacation_home_heating_stop": 3,
        "vacation_away_temp": 10,
        "vacation_away_return_day": 11,
        "vacation_away_return_month": 12,
        "vacation_away_return_year": 13,
    }
    registry = er.async_get(hass)
    old_entities = {}
    for circuit, base in legacy_bases.items():
        for field, offset in legacy_offsets.items():
            name = f"{circuit}_{field}"
            register = next(register for register in REGISTERS if register.name == name)
            old_unique_id = helpers.generate_unique_id(
                base + offset,
                register.supported_version,
                name,
            )
            entity = registry.async_get_or_create(
                "number",
                DOMAIN,
                f"vacation_entry_{old_unique_id}",
                config_entry=config_entry,
                original_name=name,
            )
            old_entities[name] = (entity.entity_id, register)

    first_entity_id = old_entities["hkr1_vacation_home_temp"][0]
    registry.async_update_entity(
        first_entity_id,
        name="My vacation temperature",
        disabled_by=RegistryEntryDisabler.USER,
    )

    helpers.migrate_entity_registry(hass, config_entry)

    for name, (entity_id, register) in old_entities.items():
        entity = registry.async_get(entity_id)
        expected_unique_id = f"vacation_entry_{helpers.generate_unique_id(register.address, register.supported_version, name)}"
        assert entity is not None
        assert entity.unique_id == expected_unique_id
    migrated_customized_entity = registry.async_get(first_entity_id)
    assert migrated_customized_entity.name == "My vacation temperature"
    assert migrated_customized_entity.disabled_by == RegistryEntryDisabler.USER


@pytest.mark.asyncio
async def test_migrate_entity_registry_preserves_raw_hkr_sensor_settings(hass, monkeypatch):
    """Renamed HKR raw sensors retain their entity IDs and registry settings."""
    config_entry = ConfigEntry(
        version=3,
        minor_version=0,
        domain=DOMAIN,
        title="HKR migration",
        data={},
        source=SOURCE_IGNORE,
        entry_id="hkr_entry",
        unique_id="hkr_entry",
        options={},
        discovery_keys={},
        subentries_data={},
    )
    await hass.config_entries.async_add(config_entry)

    raw_addresses = {
        address
        for base in (2816, 3072, 3328)
        for address in {base} | set(range(base + 11, base + 36)) | {base + 44}
    }
    registers = [
        register
        for register in REGISTERS
        if register.supported_version == 1
        and register.input_type == 0
        and register.address in raw_addresses
    ]
    assert len(registers) == 72

    registry = er.async_get(hass)
    old_entities = []
    for register in registers:
        old_raw_name = f"sc3_register_{register.address}"
        old_raw_unique_id = helpers.generate_unique_id(
            register.address,
            register.supported_version,
            old_raw_name,
        )
        old_entity = registry.async_get_or_create(
            "sensor",
            DOMAIN,
            f"hkr_entry_{old_raw_unique_id}",
            config_entry=config_entry,
            original_name=old_raw_name,
        )
        old_entities.append((old_entity.entity_id, register))

    room_influence_id = next(
        entity_id
        for entity_id, register in old_entities
        if register.name == "hkr1_room_influence"
    )
    registry.async_update_entity(
        room_influence_id,
        name="My room influence",
        disabled_by=RegistryEntryDisabler.USER,
    )
    unsupported_register = MagicMock(input_type=99, address=0, supported_version=1, name="unsupported")
    monkeypatch.setattr(helpers, "REGISTERS", [*REGISTERS, unsupported_register])

    helpers.migrate_entity_registry(hass, config_entry)

    for entity_id, register in old_entities:
        migrated_entity = registry.async_get(entity_id)
        expected_unique_id = (
            "hkr_entry_"
            f"{helpers.generate_unique_id(register.address, register.supported_version, register.name)}"
        )
        assert migrated_entity.unique_id == expected_unique_id

    migrated_entity = registry.async_get(room_influence_id)
    room_influence = next(
        register for _entity_id, register in old_entities if register.name == "hkr1_room_influence"
    )
    expected_room_influence_id = (
        "hkr_entry_"
        f"{helpers.generate_unique_id(room_influence.address, room_influence.supported_version, room_influence.name)}"
    )
    assert migrated_entity.unique_id == expected_room_influence_id
    assert migrated_entity.name == "My room influence"
    assert migrated_entity.disabled_by == RegistryEntryDisabler.USER


@pytest.mark.asyncio
async def test_migrate_entity_registry_preserves_raw_component_sensor_settings(hass):
    """Newly named component sensors keep settings from their former raw entities."""
    config_entry = ConfigEntry(
        version=3,
        minor_version=0,
        domain=DOMAIN,
        title="Component migration",
        data={},
        source=SOURCE_IGNORE,
        entry_id="component_entry",
        unique_id="component_entry",
        options={},
        discovery_keys={},
        subentries_data={},
    )
    await hass.config_entries.async_add(config_entry)

    registers_by_name = {register.name: register for register in REGISTERS}
    registers = [
        registers_by_name[name]
        for name in (
            "solvis_mia_defrost_interval",
            "solid_fuel_boiler_temperature_regulator_p",
            "external_heat_request_analog_input",
        )
    ]
    registry = er.async_get(hass)
    old_entities = []
    for register in registers:
        old_raw_name = f"sc3_register_{register.address}"
        old_raw_unique_id = helpers.generate_unique_id(
            register.address,
            register.supported_version,
            old_raw_name,
        )
        entity = registry.async_get_or_create(
            "sensor",
            DOMAIN,
            f"component_entry_{old_raw_unique_id}",
            config_entry=config_entry,
            original_name=old_raw_name,
        )
        entity = registry.async_update_entity(
            entity.entity_id,
            name=f"Customized {register.name}",
            disabled_by=RegistryEntryDisabler.USER,
        )
        old_entities.append((entity.entity_id, register))

    helpers.migrate_entity_registry(hass, config_entry)

    for entity_id, register in old_entities:
        migrated_entity = registry.async_get(entity_id)
        expected_unique_id = (
            "component_entry_"
            f"{helpers.generate_unique_id(register.address, register.supported_version, register.name)}"
        )
        assert migrated_entity.unique_id == expected_unique_id
        assert migrated_entity.name == f"Customized {register.name}"
        assert migrated_entity.disabled_by == RegistryEntryDisabler.USER


@pytest.mark.asyncio
async def test_migrate_entity_registry_enables_opted_in_raw_sensors(hass):
    """Opting in enables eligible raw sensors without overriding other disable reasons."""
    config_entry = ConfigEntry(
        version=3,
        minor_version=0,
        domain=DOMAIN,
        title="Unknown sensors",
        data={
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_solar_thermal"],
        },
        source=SOURCE_IGNORE,
        entry_id="unknown_sensors_entry",
        unique_id="unknown_sensors_entry",
        options={},
        discovery_keys={},
        subentries_data={},
    )
    await hass.config_entries.async_add(config_entry)

    registers_by_address = {
        register.address: register
        for register in REGISTERS
        if register.name.startswith("sc3_register_")
    }
    eligible_register = next(
        register
        for register in registers_by_address.values()
        if register.required_products
        and not helpers.should_skip_register(config_entry.data, register)
    )
    ineligible_register = registers_by_address[768]
    user_disabled_register = next(
        register
        for register in registers_by_address.values()
        if register.address != eligible_register.address
        and not helpers.should_skip_register(config_entry.data, register)
    )

    registry = er.async_get(hass)
    entities = {}
    for register in (eligible_register, ineligible_register, user_disabled_register):
        unique_id = helpers.generate_unique_id(
            register.address,
            register.supported_version,
            register.name,
        )
        entity = registry.async_get_or_create(
            "sensor",
            DOMAIN,
            f"{config_entry.entry_id}_{unique_id}",
            config_entry=config_entry,
            original_name=register.name,
        )
        entities[register.address] = entity.entity_id

    registry.async_update_entity(
        entities[eligible_register.address],
        disabled_by=RegistryEntryDisabler.INTEGRATION,
    )
    registry.async_update_entity(
        entities[ineligible_register.address],
        disabled_by=RegistryEntryDisabler.INTEGRATION,
    )
    registry.async_update_entity(
        entities[user_disabled_register.address],
        disabled_by=RegistryEntryDisabler.USER,
    )

    helpers.migrate_entity_registry(hass, config_entry)

    assert registry.async_get(entities[eligible_register.address]).disabled_by is None
    assert (
        registry.async_get(entities[ineligible_register.address]).disabled_by
        == RegistryEntryDisabler.INTEGRATION
    )
    assert (
        registry.async_get(entities[user_disabled_register.address]).disabled_by
        == RegistryEntryDisabler.USER
    )


# # # Tests for generate_unique_id # # #


def test_generate_unique_id_normal():
    uid = helpers.generate_unique_id(modbus_address=100, supported_version=1, name="Test Sensor")

    assert uid == "100_1_Test_Sensor"


def test_generate_unique_id_special_chars():
    uid = helpers.generate_unique_id(modbus_address=100, supported_version=1, name="@@@")

    assert uid == "100_1"


# # # Tests for write_modbus_value # # #


@pytest.mark.asyncio
async def test_write_modbus_value_success():
    unit = MagicMock()
    unit.write_register = AsyncMock(return_value=None)
    assert await helpers.write_modbus_value(unit, address=10, value=123) is True
    unit.write_register.assert_awaited_once_with(10, 123)
    unit.connect.assert_not_called()
    unit.close.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [ModbusConnectionError("connection failed"), ModbusError("write failed"), RuntimeError("unexpected")])
async def test_write_modbus_value_exception(error):
    unit = MagicMock()
    unit.write_register = AsyncMock(side_effect=error)
    assert await helpers.write_modbus_value(unit, address=10, value=-1) is False
    unit.write_register.assert_awaited_once_with(10, 65535)
    unit.connect.assert_not_called()
    unit.close.assert_not_called()


# # # Tests for process_coordinator_data # # #


def test_process_coordinator_data_none():
    available, value, attrs = helpers.process_coordinator_data(None, "test")

    assert available is False
    assert value is None
    assert attrs == {}


def test_process_coordinator_data_not_dict():
    available, value, _attrs = helpers.process_coordinator_data("invalid", "test")

    assert available is False
    assert value is None


def test_process_coordinator_data_key_missing():
    data = {"other": 42}
    available, value, attrs = helpers.process_coordinator_data(data, "test")

    assert available is None
    assert value is None
    assert attrs == {}


def test_process_coordinator_data_value_none():
    data = {"test": None}
    available, value, _attrs = helpers.process_coordinator_data(data, "test")

    assert available is False
    assert value is None


def test_process_coordinator_data_invalid_type():
    data = {"test": "string"}
    available, value, _attrs = helpers.process_coordinator_data(data, "test")

    assert available is False
    assert value is None


def test_process_coordinator_data_error_value():
    data = {"test": -300}
    available, value, _attrs = helpers.process_coordinator_data(data, "test")

    assert available is False
    assert value is None


def test_process_coordinator_data_valid():
    data = {"test": 42}
    available, value, attrs = helpers.process_coordinator_data(data, "test")

    assert available is True
    assert value == 42
    assert attrs == {"raw_value": 42}


# # # Tests for should_skip_register # # #


def test_should_skip_register_no_conf_option():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: False}
    reg = DummyRegister(name="sensor", address=10, conf_option=0, supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is False


def test_should_skip_register_conf_option_disabled():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: False}
    reg = DummyRegister(name="sensor", address=10, conf_option=1, supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is True


def test_should_skip_register_tuple_missing_second_option():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: True, CONF_OPTION_2: False}
    reg = DummyRegister(name="sensor", address=10, conf_option=(1, 2), supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is True


def test_should_skip_register_version_mismatch():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: True}
    reg = DummyRegister(name="sensor", address=10, conf_option=1, supported_version=2)

    assert helpers.should_skip_register(entry_data, reg) is True


def test_should_skip_register_ok():
    entry_data = {DEVICE_VERSION: "2", CONF_OPTION_1: True}
    reg = DummyRegister(name="sensor", address=10, conf_option=1, supported_version=2)

    assert helpers.should_skip_register(entry_data, reg) is False


def test_should_skip_register_tuple_all_true():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: True, CONF_OPTION_2: True}
    reg = DummyRegister(name="sensor", address=10, conf_option=(1, 2), supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is False


def test_should_skip_register_tuple_missing_option():
    entry_data = {DEVICE_VERSION: "1", CONF_OPTION_1: True, CONF_OPTION_2: False}
    reg = DummyRegister(name="sensor", address=10, conf_option=(1, 2), supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is True


def test_should_skip_register_sc3_for_sc2():
    entry_data = {DEVICE_VERSION: "2", CONF_OPTION_1: True}
    reg = DummyRegister(name="sensor", address=10, conf_option=1, supported_version=1)

    assert helpers.should_skip_register(entry_data, reg) is True


def test_should_skip_product_specific_registers_without_matching_product():
    registers = {register.name: register for register in REGISTERS}
    mia_sensor = registers["solvis_mia_defrost_interval"]
    lino_sensor = registers["lino_charging_pump_regulation_time"]
    mia_meter = registers["warm_water_mia_meter_pulses_per_liter"]
    lino_mode = registers["warm_water_lino3_setpoint_mode"]
    burner_warm_water = registers["warm_water_reheat_burner_output"]
    heatpump_warm_water = registers["warm_water_reheat_heatpump_output_percent"]

    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_OPTION_4: True}, mia_sensor
    ) is True
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_lea_pro"],
        },
        mia_sensor,
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_max"]},
        lino_sensor,
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: None}, mia_meter
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_max"]}, lino_mode
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1"}, burner_warm_water
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1"}, heatpump_warm_water
    ) is True


def test_should_load_product_specific_registers_for_matching_product():
    registers = {register.name: register for register in REGISTERS}
    mia_sensor = registers["solvis_mia_defrost_interval"]
    lino_sensor = registers["lino_charging_pump_regulation_time"]

    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
        },
        mia_sensor,
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: "solvis_mia",
        },
        registers["warm_water_mia_meter_pulses_per_liter"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_SYSTEM_PRODUCTS: ["solvis_gas_burner"],
        },
        registers["warm_water_reheat_burner_output"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_lea_pro"],
        },
        registers["warm_water_reheat_heatpump_output_percent"],
    ) is False
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_lino"]},
        lino_sensor,
    ) is False
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_lino"]},
        registers["warm_water_lino3_setpoint_mode"],
    ) is False


def test_product_requirements_cover_existing_and_raw_component_registers():
    registers = {register.name: register for register in REGISTERS}

    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
        },
        registers["heatpump_energy_thermal"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_max"],
        },
        registers["heatpump_energy_thermal"],
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_mia"]},
        registers["burner_energy_thermal"],
    ) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: ["solvis_gas_burner"]},
        registers["burner_energy_thermal"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_3: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_solar_thermal"],
        },
        registers["solar_energy"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_8: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_tim"],
        },
        registers["pv2heat_energy"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
        },
        registers["heatpump_hybrid_heating_bivalence_temp"],
    ) is True
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_OPTION_4: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia", "solvis_gas_burner"],
        },
        registers["heatpump_hybrid_heating_bivalence_temp"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_lino"],
        },
        registers["sc3_register_1032"],
    ) is False
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
        },
        registers["sc3_register_1032"],
    ) is True
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_gas_burner"],
        },
        registers["sc3_register_768"],
    ) is False


def test_sc2_registers_keep_legacy_behavior_without_product_selection():
    registers = {register.name: register for register in REGISTERS}

    assert helpers.should_skip_register(
        {DEVICE_VERSION: "2", CONF_OPTION_3: True}, registers["solar_energy"]
    ) is False
    assert helpers.should_skip_register(
        {DEVICE_VERSION: 2}, registers["burner_modulation_o1"]
    ) is False


def test_register_product_requirement_helpers_cover_hybrid_and_solar():
    assert _sc3_component_required_product_groups("heatpump_hybrid_heating_bivalence_temp") == (
        SOLVIS_HEATPUMP_PRODUCTS,
        SOLVIS_BURNER_PRODUCTS,
    )
    assert _sc3_raw_register_required_products(1280) == SOLVIS_SOLAR_PRODUCTS


def test_register_without_product_requirements_accepts_single_product_string():
    register = DummyRegister(
        name="ordinary_register",
        address=42,
        conf_option=0,
        supported_version=1,
    )

    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_SYSTEM_PRODUCTS: "solvis_solar_thermal"},
        register,
    ) is False


def test_sc3_raw_analog_output_registers_require_matching_products():
    registers = {register.address: register for register in REGISTERS}
    burner_products = ("solvis_gas_burner", "solvis_oil_burner")
    heatpump_products = ("solvis_leo", "solvis_lea_pro", "solvis_mia", "solvis_pia")

    for address in range(3841, 3845):
        assert registers[address].required_products == burner_products
    for address in (*range(3846, 3850), *range(3851, 3855)):
        assert registers[address].required_products == ("solvis_solar_thermal",)
    for address in range(3856, 3860):
        assert registers[address].required_products == heatpump_products

    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
        },
        registers[3846],
    ) is True
    assert helpers.should_skip_register(
        {
            DEVICE_VERSION: "1",
            CONF_UNKNOWN_SENSORS: True,
            CONF_SYSTEM_PRODUCTS: ["solvis_solar_thermal"],
        },
        registers[3846],
    ) is False


def test_all_component_register_families_have_product_requirements():
    product_specific_prefixes = (
        "solvis_lea_",
        "solvis_mia_",
        "heatpump_",
        "burner_",
        "solid_fuel_boiler_",
        "foreign_boiler_",
        "lino_",
        "lino_or_foreign_boiler_",
        "external_heat_request_",
        "solar_",
        "pv2heat_",
        "warm_water_mia_",
        "warm_water_lino3_",
        "warm_water_reheat_burner_",
        "warm_water_reheat_heatpump_",
    )
    missing_requirements = [
        register.name
        for register in REGISTERS
        if register.supported_version != 2
        and register.name.startswith(product_specific_prefixes)
        and not register.required_products
        and not register.required_product_groups
    ]

    assert missing_requirements == []


def test_sc3_coefficient_registers_preserve_two_decimal_precision():
    registers_by_address = {register.address: register for register in REGISTERS}
    for address in (846, 848, 870, 872, 957, 959, 960, 962, 963, 965):
        assert registers_by_address[address].suggested_precision >= 2


def test_unknown_sc3_registers_are_opt_in_and_keep_product_filters():
    raw_registers = [
        register for register in REGISTERS if register.name.startswith("sc3_register_")
    ]
    unassociated_register = next(
        register for register in raw_registers if not register.required_products
    )
    product_register = next(
        register for register in raw_registers if register.required_products
    )

    assert helpers.should_skip_register({DEVICE_VERSION: "1"}, unassociated_register) is True
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_UNKNOWN_SENSORS: True}, unassociated_register
    ) is False
    assert helpers.should_skip_register(
        {DEVICE_VERSION: "1", CONF_UNKNOWN_SENSORS: True}, product_register
    ) is True


def test_sc3_solar_and_vacation_numbers_are_supported():
    """Check SC3-only writable options use the expected register metadata."""
    registers = {register.address: register for register in REGISTERS}
    expected_addresses = {
        1542,
        1543,
        1798,
        1799,
    } | set(range(2852, 2860)) | set(range(3108, 3116)) | set(range(3364, 3372))
    supported_registers = [registers[address] for address in expected_addresses]

    assert all(register.input_type == 2 for register in supported_registers)
    assert all(register.register == 2 for register in supported_registers)
    assert all(register.supported_version == 1 for register in supported_registers)
    assert all(register.poll_rate == 1 for register in supported_registers)
    assert registers[2854].multiplier == 0.25
    assert registers[2854].range_data == (0, 23.75)
    assert registers[3108].conf_option == 1
    assert registers[3364].conf_option == 2


def test_sc3_raw_registers_are_available_and_disabled_by_default():
    """Check every undocumented readable SC3 address is exposed as a raw sensor."""
    raw_registers = [
        register for register in REGISTERS if register.name.startswith("sc3_register_")
    ]
    addresses = {register.address for register in raw_registers}

    assert len(raw_registers) == 462
    assert len(addresses) == 462
    assert addresses.isdisjoint(
        register.address
        for register in REGISTERS
        if not register.name.startswith("sc3_register_")
    )
    assert all(register.input_type == 0 for register in raw_registers)
    assert all(register.enabled_by_default is False for register in raw_registers)
    assert all(register.supported_version == 1 for register in raw_registers)
    assert all(register.poll_rate == 1 for register in raw_registers)
    assert all(register.raw_unsigned is True for register in raw_registers)
    assert all(register.multiplier == 1 for register in raw_registers)
    assert all(
        register.register == (2 if register.address < 32768 else 1)
        for register in raw_registers
    )


def test_sc3_tagged_component_registers_are_named_disabled_and_documented():
    """Check tagged SC3 component registers are unique, documented, and polled slowly."""
    fields = (
        *_SC3_HEATPUMP_SENSOR_FIELDS,
        *_SC3_BURNER_SENSOR_FIELDS,
        *_SC3_SOLID_FUEL_SENSOR_FIELDS,
    )
    expected_names = {field[0] for field in fields}
    registers = [register for register in REGISTERS if register.name in expected_names]
    addresses = {register.address for register in registers}

    assert len(expected_names) == 147
    assert {register.name for register in registers} == expected_names
    assert len(registers) == len(addresses) == 147
    assert all(register.input_type == 0 for register in registers)
    assert all(register.enabled_by_default is False for register in registers)
    assert all(register.supported_version == 1 for register in registers)
    assert all(register.poll_rate == 1 for register in registers)
    assert all(register.entity_category == "diagnostic" for register in registers)
    assert all(
        register.register == (2 if register.address < 32768 else 1)
        for register in registers
    )
    assert addresses.isdisjoint({187, 890})

    registers_by_address = {register.address: register for register in registers}
    assert registers_by_address[1034].unit == "K"
    assert registers_by_address[1034].multiplier == 0.01
    assert registers_by_address[1037].unit == "°C"
    assert registers_by_address[1041].unit == "°C"
    assert registers_by_address[844].unit is None
    assert registers_by_address[33042].unit == "mV"

    registers_by_name = {register.name: register for register in registers}
    all_registers_by_name = {register.name: register for register in REGISTERS}
    assert all(
        registers_by_name[name].required_products == ("solvis_mia",)
        for name in expected_names
        if name.startswith("solvis_mia_")
    )
    assert all(
        registers_by_name[name].required_products == ("solvis_lea_pro",)
        for name in expected_names
        if name.startswith("solvis_lea_")
    )
    assert registers_by_name["burner_heating_buffer_start_delta"].required_products == (
        "solvis_gas_burner",
        "solvis_oil_burner",
    )
    assert registers_by_name["solid_fuel_boiler_minimum_temperature"].required_products == (
        "solvis_lino",
        "solvis_bruno",
        "solvis_fireplace_pellet",
        "solvis_gas_burner",
        "solvis_oil_burner",
    )
    assert all_registers_by_name["warm_water_reheat_burner_output"].required_products == (
        "solvis_gas_burner",
        "solvis_oil_burner",
    )
    assert all_registers_by_name["warm_water_mia_meter_pulses_per_liter"].conf_option == 4
    assert all_registers_by_name["warm_water_reheat_heatpump_output_percent"].conf_option == 4

    supported_entities = Path("supported-entities.md").read_text(encoding="utf-8")
    polling_groups = Path("polling-groups.md").read_text(encoding="utf-8")
    assert all(name in supported_entities for name in expected_names)
    documented_addresses = {
        name: int(address)
        for address, name in re.findall(
            r"^\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|",
            supported_entities,
            re.MULTILINE,
        )
    }
    assert {
        register.name: register.address for register in registers
    } == {name: documented_addresses[name] for name in expected_names}
    missing_polling_names = expected_names - set(polling_groups.split())
    assert not missing_polling_names

    translation_path = (
        Path("custom_components") / "solvis_control" / "translations"
    )
    translations = [
        json.loads(path.read_text(encoding="utf-8"))["entity"]["sensor"]
        for path in translation_path.glob("*.json")
    ]
    assert len(translations) == 4
    assert all(
        name in translation and translation[name].get("name")
        for name in expected_names
        for translation in translations
    )


def test_sc3_solar_registers_are_named_disabled_sensors():
    """Check all read-only solar registers are modeled as disabled sensors."""
    solar_registers = {
        register.address: register
        for register in REGISTERS
        if register.name.startswith("solar_")
        and register.input_type == 0
        and register.supported_version == 1
        and register.address in set(range(1280, 1311))
        | set(range(1536, 1549))
        | set(range(1792, 1805))
    }
    expected_addresses = (
        set(range(1280, 1311))
        | set(range(1536, 1542))
        | set(range(1544, 1549))
        | set(range(1792, 1798))
        | set(range(1800, 1805))
    )

    assert set(solar_registers) == expected_addresses
    assert len(solar_registers) == 53
    assert all(register.input_type == 0 for register in solar_registers.values())
    assert all(register.register == 2 for register in solar_registers.values())
    assert all(register.enabled_by_default is False for register in solar_registers.values())
    assert all(register.conf_option == 3 for register in solar_registers.values())
    assert all(register.poll_rate == 1 for register in solar_registers.values())
    assert all(register.entity_category == "diagnostic" for register in solar_registers.values())
    assert all(not register.name.startswith("sc3_register_") for register in solar_registers.values())
    assert (
        {register.address for register in REGISTERS if register.name.startswith("sc3_register_")}
        & expected_addresses
        == set()
    )


def test_sc3_warm_water_registers_are_named_disabled_sensors():
    """Check all readable warm-water parameter registers are named sensors."""
    warm_water_addresses = (
        {2304}
        | set(range(2306, 2314))
        | set(range(2315, 2322))
        | set(range(2323, 2328))
        | set(range(2328, 2392))
    )
    warm_water_registers = {
        register.address: register
        for register in REGISTERS
        if register.address in warm_water_addresses
    }

    assert set(warm_water_registers) == warm_water_addresses
    assert len(warm_water_registers) == 85
    assert all(
        register.input_type == 0 for register in warm_water_registers.values()
    )
    assert all(register.register == 2 for register in warm_water_registers.values())
    assert all(register.enabled_by_default is False for register in warm_water_registers.values())
    assert all(register.supported_version == 1 for register in warm_water_registers.values())
    assert all(register.poll_rate == 1 for register in warm_water_registers.values())
    assert all(
        register.entity_category == "diagnostic"
        for register in warm_water_registers.values()
    )
    assert all(
        register.name.startswith("warm_water_")
        for register in warm_water_registers.values()
    )
    raw_addresses = {
        register.address
        for register in REGISTERS
        if register.name.startswith("sc3_register_")
    }
    assert raw_addresses.isdisjoint(warm_water_addresses)
    assert warm_water_registers[2306].multiplier == 0.1
    assert warm_water_registers[2354].multiplier == 0.5
    assert warm_water_registers[2359].multiplier == 0.25
    assert warm_water_registers[2391].multiplier == 0.1
    assert warm_water_registers[2318].unit == "%"
    assert warm_water_registers[2304].unit is None
    assert warm_water_registers[2327].unit is None
    assert warm_water_registers[2338].unit is None
    assert warm_water_registers[2357].unit is None
    assert warm_water_registers[2367].unit is None
    assert warm_water_registers[2385].unit is None
    assert warm_water_registers[2387].unit is None


def test_sc3_heating_circuit_registers_are_named_with_units():
    """Check all HKR1-3 registers are represented by meaningful entities."""
    circuit_bases = {1: (2816, 0), 2: (3072, 1), 3: (3328, 2)}
    expected_sensor_names = {
        "status_raw",
        "room_influence",
        "start_overshoot",
        "preheat_time",
        "flow_temp_max",
        "flow_temp_min",
        "offset",
        "offset_correction",
        "averaging_period",
        "room_temp_shutoff_enabled",
        "room_temp_shutoff_hysteresis",
        "outdoor_temp_max_shutoff_enabled",
        "outdoor_temp_max",
        "outdoor_temp_max_shutoff_hysteresis",
        "outdoor_temp_min_shutoff_enabled",
        "outdoor_temp_min",
        "outdoor_temp_min_shutoff_hysteresis",
        "frost_outdoor_temp",
        "frost_room_temp",
        "mixer_total_runtime",
        "mixer_cycle_time",
        "mixer_runtime_factor",
        "day_temp_time_limit",
        "day_duration_time_limit",
        "setback_temp_time_limit",
        "setback_duration_time_limit",
        "mixer_start_phase",
    }
    expected_sensor_addresses = {
        address
        for base, _conf_option in circuit_bases.values()
        for address in ({base} | set(range(base + 11, base + 36)) | {base + 44})
    }
    sensor_registers = {
        register.address: register
        for register in REGISTERS
        if register.supported_version == 1
        and register.address in expected_sensor_addresses
    }

    assert set(sensor_registers) == expected_sensor_addresses
    assert len(sensor_registers) == 81
    for circuit, (_base, conf_option) in circuit_bases.items():
        circuit_registers = {
            register.name.removeprefix(f"hkr{circuit}_"): register
            for register in sensor_registers.values()
            if register.name.startswith(f"hkr{circuit}_")
        }
        assert set(circuit_registers) == expected_sensor_names
        assert all(register.conf_option == conf_option for register in circuit_registers.values())
        assert all(register.register == 2 for register in circuit_registers.values())
        assert all(register.poll_rate == 1 for register in circuit_registers.values())
        assert all(register.enabled_by_default is False for register in circuit_registers.values())
        assert all(register.entity_category == "diagnostic" for register in circuit_registers.values())
        assert all(register.input_type in (0, 4) for register in circuit_registers.values())
        assert all(not register.name.startswith("sc3_register_") for register in circuit_registers.values())

    binary_sensor_names = {
        f"hkr{circuit}_{suffix}"
        for circuit in circuit_bases
        for suffix in (
            "room_temp_shutoff_enabled",
            "outdoor_temp_max_shutoff_enabled",
            "outdoor_temp_min_shutoff_enabled",
        )
    }
    assert {
        register.name
        for register in sensor_registers.values()
        if register.input_type == 4
    } == binary_sensor_names

    expected_number_addresses = {
        f"hkr{circuit}_{name}": base + offset
        for circuit, (base, _conf_option) in circuit_bases.items()
        for name, offset in (
            ("vacation_home_temp", 36),
            ("vacation_home_duration", 37),
            ("vacation_home_heating_start", 38),
            ("vacation_home_heating_stop", 39),
            ("vacation_away_temp", 40),
            ("vacation_away_return_day", 41),
            ("vacation_away_return_month", 42),
            ("vacation_away_return_year", 43),
        )
    }
    numbers_by_name = {
        register.name: register
        for register in REGISTERS
        if register.supported_version == 1 and register.name in expected_number_addresses
    }
    assert {
        name: register.address for name, register in numbers_by_name.items()
    } == expected_number_addresses
    assert numbers_by_name["hkr1_vacation_home_heating_start"].unit == "h"
    assert numbers_by_name["hkr1_vacation_home_heating_start"].multiplier == 0.25
    assert numbers_by_name["hkr1_vacation_home_heating_start"].step_size == 0.25
    assert not {
        register.address
        for register in REGISTERS
        if register.address in {2870, 2871, 2872, 2873, 2880, 2881, 2882, 2883}
    }

    expected_units_and_classes = {
        "hkr1_status_raw": (None, None, 1),
        "hkr1_room_influence": ("%", None, 1),
        "hkr1_preheat_time": ("min", "duration", 1),
        "hkr1_flow_temp_max": ("°C", "temperature", 1),
        "hkr1_offset": ("K", "temperature_delta", 1),
        "hkr1_mixer_total_runtime": ("s", "duration", 1),
        "hkr1_mixer_runtime_factor": ("s/K", None, 0.1),
        "hkr1_day_duration_time_limit": ("h", "duration", 1),
        "hkr1_mixer_start_phase": ("s", "duration", 1),
    }
    registers_by_name = {register.name: register for register in sensor_registers.values()}
    for name, (unit, device_class, multiplier) in expected_units_and_classes.items():
        register = registers_by_name[name]
        assert register.unit == unit
        assert register.device_class == device_class
        assert register.multiplier == multiplier
    assert registers_by_name["hkr1_status_raw"].raw_unsigned is True


def test_sc3_heating_circuit_entities_are_documented_and_translated():
    """Check every new SC3 HKR entity is in docs, polling, and all locales."""
    hkr_addresses = {
        address
        for base in (2816, 3072, 3328)
        for address in {base} | set(range(base + 11, base + 45))
    }
    hkr_registers = [
        register
        for register in REGISTERS
        if register.supported_version == 1 and register.address in hkr_addresses
    ]
    translation_path = (
        Path(__file__).parent.parent
        / "custom_components"
        / "solvis_control"
        / "translations"
    )
    translations = [
        json.loads(path.read_text(encoding="utf-8"))["entity"]
        for path in translation_path.glob("*.json")
    ]
    supported_entities = (Path(__file__).parent.parent / "supported-entities.md").read_text(
        encoding="utf-8"
    )
    polling_groups = (Path(__file__).parent.parent / "polling-groups.md").read_text(
        encoding="utf-8"
    )

    assert len(hkr_registers) == 105
    assert len(translations) == 4
    for register in hkr_registers:
        platform = {0: "sensor", 2: "number", 4: "binary_sensor"}[register.input_type]
        assert all(register.name in entities[platform] for entities in translations)
        assert register.name in supported_entities
        assert register.name in polling_groups


def test_sensor_device_classes_match_supported_measurement_units():
    """Check device classes and canonical units for added SC3 measurements."""
    registers_by_address = {
        (register.address, register.supported_version): register
        for register in REGISTERS
    }
    expected = {
        (1282, 1): ("K", "temperature_delta"),
        (1305, 1): ("bar", "pressure"),
        (1307, 1): ("V", "voltage"),
        (1547, 1): ("s", "duration"),
        (1795, 1): ("K", "temperature"),
        (2306, 1): ("K", "temperature_delta"),
        (2307, 1): ("s", "duration"),
        (2313, 1): ("°C", "temperature"),
        (2323, 1): ("L/min", "volume_flow_rate"),
        (2391, 1): ("kW", "power"),
        (33040, 1): ("L/h", "volume_flow_rate"),
        (33040, 2): ("L/min", "volume_flow_rate"),
        (33041, 1): ("L/min", "volume_flow_rate"),
        (33041, 2): ("L/min", "volume_flow_rate"),
    }

    for key, (unit, device_class) in expected.items():
        register = registers_by_address[key]
        assert register.unit == unit
        assert register.device_class == device_class


def test_sc3_solar_pump_speed_limits_match_circuits():
    """Check writable pump limits belong to the solar circuit at their address."""
    registers_by_name = {
        register.name: register
        for register in REGISTERS
        if register.supported_version == 1 and register.input_type == 2
    }
    expected_addresses = {
        "solar_secondary_pump_speed_max": 1542,
        "solar_secondary_pump_speed_min": 1543,
        "solar_primary_pump_speed_max": 1798,
        "solar_primary_pump_speed_min": 1799,
    }

    assert {
        name: registers_by_name[name].address for name in expected_addresses
    } == expected_addresses


def test_should_skip_register_invalid_device_version():
    entry_data = {DEVICE_VERSION: "invalid", CONF_OPTION_1: True}
    reg = DummyRegister("sensor", 10, 0, 2)  # supported_version=2

    assert helpers.should_skip_register(entry_data, reg) is False


# # # Tests for async_setup_solvis_entities # # #


@pytest.mark.asyncio
async def test_async_setup_solvis_entities_sensor(monkeypatch):
    dummy_register = DummyRegister("Test Sensor", 101, 1, 1)
    dummy_register.unit = "°C"
    dummy_register.device_class = "temperature"
    dummy_register.state_class = "measurement"
    dummy_register.entity_category = "diagnostic"
    dummy_register.suggested_precision = 1
    dummy_register.options = None
    dummy_register.input_type = 0
    dummy_register.enabled_by_default = True
    dummy_register.data_processing = 0

    monkeypatch.setattr(helpers, "REGISTERS", [dummy_register])

    dummy_entry = DummyConfigEntry()
    dummy_entry.entry_id = "test_entry"

    class DummyHass:
        def __init__(self):
            self.data = {DOMAIN: {dummy_entry.entry_id: {DATA_COORDINATOR: object()}}}
            self.config = type("DummyConfig", (), {"config_dir": "."})()
            self.bus = object()

    async def dummy_remove_old_entities(hass, entry_id, active_entity_ids, platform=None):
        return

    monkeypatch.setattr(helpers, "remove_old_entities", dummy_remove_old_entities)
    dummy_hass = DummyHass()
    created_entities = []

    def dummy_add_entities(entities):
        created_entities.extend(entities)

    await helpers.async_setup_solvis_entities(
        dummy_hass,
        dummy_entry,
        dummy_add_entities,
        entity_cls=SolvisSensor,
        input_type=0,
    )

    assert len(created_entities) == 1
    sensor = created_entities[0]
    assert sensor.native_unit_of_measurement == "°C"
    assert sensor.device_class == "temperature"
    assert sensor.state_class == "measurement"
    assert sensor.entity_category == EntityCategory.DIAGNOSTIC
    assert sensor.suggested_display_precision == 1


@pytest.mark.asyncio
async def test_async_setup_solvis_entities_enables_opted_in_unknown_sensor(monkeypatch):
    raw_register = DummyRegister("sc3_register_500", 500, 0, 1, poll_rate=1, poll_time=0)
    raw_register.input_type = 0
    raw_register.enabled_by_default = False
    raw_register.unit = None
    raw_register.device_class = None
    raw_register.state_class = None
    raw_register.entity_category = "diagnostic"
    raw_register.suggested_precision = 0
    raw_register.data_processing = 0
    raw_register.options = None
    monkeypatch.setattr(helpers, "REGISTERS", [raw_register])

    dummy_entry = DummyConfigEntry({
        DEVICE_VERSION: 1,
        CONF_HOST: "127.0.0.1",
        CONF_NAME: "TestDevice",
        CONF_UNKNOWN_SENSORS: True,
    })
    dummy_entry.entry_id = "test_entry"

    class DummyHass:
        def __init__(self):
            self.data = {DOMAIN: {dummy_entry.entry_id: {DATA_COORDINATOR: object()}}}
            self.config = type("DummyConfig", (), {"config_dir": "."})()
            self.bus = object()

    async def dummy_remove_old_entities(hass, entry_id, active_entity_ids, platform=None):
        return

    monkeypatch.setattr(helpers, "remove_old_entities", dummy_remove_old_entities)
    created_entities = []

    await helpers.async_setup_solvis_entities(
        DummyHass(),
        dummy_entry,
        created_entities.extend,
        entity_cls=SolvisSensor,
        input_type=0,
    )

    assert len(created_entities) == 1
    assert created_entities[0].entity_registry_enabled_default is True
