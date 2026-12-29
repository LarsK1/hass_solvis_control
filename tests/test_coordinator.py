"""Tests for Solvis Modbus Coordinator.

Version: v2.1.0 # x-release-please-version
"""

import asyncio
from unittest.mock import MagicMock

from modbus_connection import (
    IllegalDataAddressError,
    IllegalDataValueError,
    ModbusConnectionError,
    ModbusProtocolError,
    ModbusTimeoutError,
    ModbusUnit,
)
import pytest

from custom_components.solvis_control.const import CONF_UNKNOWN_SENSORS, DEVICE_VERSION
from custom_components.solvis_control.coordinator import (
    SolvisModbusCoordinator,
    _parse_version_parts,
)
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import UpdateFailed
from tests.dummies import DummyConfigEntry, DummyEntity, DummyEntityRegistry, DummyRegister


@pytest.mark.parametrize("version", [None, ""])
def test_parse_version_parts_without_version(version):
    assert _parse_version_parts(version) == ()


@pytest.fixture
def dummy_coordinator(monkeypatch, dummy_config_entry, dummy_entity_registry):
    unit = MagicMock(spec_set=ModbusUnit)
    unit.read_input_registers.return_value = [123]
    unit.read_holding_registers.return_value = [123]
    dummy_config_entry.runtime_data["modbus"] = unit
    monkeypatch.setattr(er, "async_get", lambda hass: dummy_entity_registry)
    return SolvisModbusCoordinator(MagicMock(), dummy_config_entry)


@pytest.fixture
def patch_registers(monkeypatch):
    dummy_register = DummyRegister(
        name="dummy_sensor",
        address=100,
        conf_option=0,  # 0: always process
        supported_version=0,  # supported by both device versions
        poll_rate=0,  # DEFAULT_POLL_GROUP
        poll_time=0,  # it's polling time!
        reg=1,  # read input register
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    return dummy_register


@pytest.mark.asyncio
async def test_async_update_data_success(dummy_coordinator, patch_registers):
    data = await dummy_coordinator._async_update_data()

    assert "dummy_sensor" in data
    assert data["dummy_sensor"] == 123
    assert dummy_coordinator.modbus is dummy_coordinator.config_entry.runtime_data["modbus"]
    dummy_coordinator.modbus.read_input_registers.assert_awaited_once_with(address=100, count=1)
    dummy_coordinator.modbus.read_holding_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_unknown_sensor_is_polled_only_when_config_option_is_enabled(
    dummy_coordinator, monkeypatch
):
    register = DummyRegister(
        name="sc3_register_500",
        address=500,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
    )
    register.enabled_by_default = False
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [register])

    data = await dummy_coordinator._async_update_data()
    assert register.name not in data
    dummy_coordinator.modbus.read_input_registers.assert_not_awaited()

    dummy_coordinator.config_entry.data[CONF_UNKNOWN_SENSORS] = True
    register.poll_time = 0
    data = await dummy_coordinator._async_update_data()

    assert data[register.name] == 123
    dummy_coordinator.modbus.read_input_registers.assert_awaited_once_with(address=500, count=1)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("raw", "byte_swap", "multiplier", "absolute", "expected"),
    [
        (0, 0, 1, False, 0),
        (32767, 0, 1, False, 32767),
        (32768, 0, 1, False, -32768),
        (65535, 0, 0.1, False, -0.1),
        (255, 1, 1, False, -256),
        (65408, 1, 1, False, -32513),
        (65535, 0, 0.1, True, 0.1),
    ],
)
async def test_signed_conversion(dummy_coordinator, patch_registers, raw, byte_swap, multiplier, absolute, expected):
    patch_registers.byte_swap = byte_swap
    patch_registers.multiplier = multiplier
    patch_registers.absolute_value = absolute
    dummy_coordinator.modbus.read_input_registers.return_value = [raw]

    data = await dummy_coordinator._async_update_data()

    assert data[patch_registers.name] == expected


@pytest.mark.asyncio
@pytest.mark.parametrize(("raw", "expected"), [(1, 0.001), (123, 0.123)])
async def test_scaled_register_preserves_declared_precision(
    monkeypatch, raw, expected
):
    register = DummyRegister(
        "scaled_sensor",
        100,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        multiplier=0.001,
    )
    register.suggested_precision = 3
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [register])

    modbus = MagicMock(spec_set=ModbusUnit)
    modbus.read_input_registers.return_value = [raw]
    config_entry = DummyConfigEntry()
    config_entry.runtime_data["modbus"] = modbus
    monkeypatch.setattr(er, "async_get", lambda hass: DummyEntityRegistry())
    coordinator = object.__new__(SolvisModbusCoordinator)
    coordinator.config_entry = config_entry
    coordinator.hass = MagicMock()
    coordinator.modbus = modbus
    coordinator.supported_version = config_entry.data[DEVICE_VERSION]
    coordinator.poll_rate_high = config_entry.data["poll_rate_high"]
    coordinator.poll_rate_default = config_entry.data["poll_rate_default"]
    coordinator.poll_rate_slow = config_entry.data["poll_rate_slow"]
    coordinator.data = None

    data = await coordinator._async_update_data()

    assert data[register.name] == expected


@pytest.mark.asyncio
async def test_holding_register_read(dummy_coordinator, patch_registers):
    patch_registers.register = 2
    dummy_coordinator.modbus.read_holding_registers.return_value = [42]

    assert (await dummy_coordinator._async_update_data())[patch_registers.name] == 42
    dummy_coordinator.modbus.read_holding_registers.assert_awaited_once_with(address=100, count=1)
    dummy_coordinator.modbus.read_input_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_async_update_data_skips_disabled_entity(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        "disabled_sensor", 200, 0, 1, poll_rate=0, poll_time=0
    )
    entity = DummyEntity(
        "dummy_entry_200_1_disabled_sensor", "sensor.disabled_sensor", disabled=True
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    monkeypatch.setattr(
        er,
        "async_get",
        lambda hass: DummyEntityRegistry({entity.entity_id: entity}),
    )

    data = await dummy_coordinator._async_update_data()

    assert "disabled_sensor" not in data
    dummy_coordinator.modbus.read_input_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_unsigned_raw_register_preserves_high_bit(dummy_coordinator, patch_registers):
    patch_registers.raw_unsigned = True
    dummy_coordinator.modbus.read_input_registers.return_value = [65535]

    data = await dummy_coordinator._async_update_data()

    assert data[patch_registers.name] == 65535


@pytest.mark.asyncio
async def test_async_update_data_skip_poll_rate(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="slow_sensor",
        address=200,
        conf_option=0,
        supported_version=1,
        poll_rate=0,  # DEFAULT_POLL_GROUP
        poll_time=5,  # no polling time
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    dummy_coordinator.poll_rate_high = 2
    data = await dummy_coordinator._async_update_data()

    assert "slow_sensor" not in data
    assert dummy_register.poll_time == 3


@pytest.mark.asyncio
async def test_async_update_data_invalid_response(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="invalid_sensor",
        address=300,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])

    dummy_coordinator.modbus.read_input_registers.return_value = []

    with pytest.raises(UpdateFailed):
        await dummy_coordinator._async_update_data()


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [ModbusConnectionError("connection lost"), ModbusTimeoutError("timeout"), IllegalDataValueError()])
async def test_async_update_data_modbus_exception(dummy_coordinator, monkeypatch, error):
    dummy_register = DummyRegister(
        name="error_sensor",
        address=400,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])

    dummy_coordinator.modbus.read_input_registers.side_effect = error

    with pytest.raises(UpdateFailed) as exc_info:
        await dummy_coordinator._async_update_data()
    assert exc_info.value.__cause__ is error


@pytest.mark.asyncio
@pytest.mark.parametrize(("version", "retries"), [(1, 1), (2, 3)])
@pytest.mark.parametrize("error_type", [ModbusTimeoutError, ModbusConnectionError])
@pytest.mark.parametrize("register_type", [1, 2])
async def test_read_retries_transport_errors(dummy_coordinator, patch_registers, version, retries, error_type, register_type, monkeypatch):
    dummy_coordinator.supported_version = version
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = version
    patch_registers.register = register_type
    read = dummy_coordinator.modbus.read_input_registers if register_type == 1 else dummy_coordinator.modbus.read_holding_registers
    read.side_effect = [error_type("temporary failure") for _ in range(retries)] + [[456]]

    async def no_sleep(seconds):
        pass

    monkeypatch.setattr(asyncio, "sleep", no_sleep)
    assert (await dummy_coordinator._async_update_data())[patch_registers.name] == 456
    assert read.await_count == retries + 1
    dummy_coordinator.modbus.disconnect.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(("version", "retries"), [(1, 1), (2, 3)])
@pytest.mark.parametrize("error_type", [ModbusTimeoutError, ModbusConnectionError])
async def test_read_retries_exhausted(dummy_coordinator, patch_registers, version, retries, error_type):
    dummy_coordinator.supported_version = version
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = version
    error = error_type("permanent failure")
    dummy_coordinator.modbus.read_input_registers.side_effect = error

    with pytest.raises(UpdateFailed) as exc_info:
        await dummy_coordinator._async_update_data()
    assert exc_info.value.__cause__ is error
    assert dummy_coordinator.modbus.read_input_registers.await_count == retries + 1
    dummy_coordinator.modbus.disconnect.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("version", [1, 2])
@pytest.mark.parametrize("register_type", [1, 2])
@pytest.mark.parametrize("error", [IllegalDataValueError(), IllegalDataAddressError(), ModbusProtocolError("bad frame")])
async def test_read_does_not_retry_device_errors(dummy_coordinator, patch_registers, version, register_type, error):
    dummy_coordinator.supported_version = version
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = version
    patch_registers.register = register_type
    read = dummy_coordinator.modbus.read_input_registers if register_type == 1 else dummy_coordinator.modbus.read_holding_registers
    read.side_effect = error

    if isinstance(error, IllegalDataAddressError):
        assert (await dummy_coordinator._async_update_data())[patch_registers.name] == -300
    else:
        with pytest.raises(UpdateFailed) as exc_info:
            await dummy_coordinator._async_update_data()
        assert exc_info.value.__cause__ is error
    read.assert_awaited_once_with(address=100, count=1)


@pytest.mark.asyncio
async def test_sc2_retry_followed_by_illegal_address_does_not_retry_again(dummy_coordinator, patch_registers, monkeypatch):
    dummy_coordinator.supported_version = 2
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    events = []

    async def read(address, count):
        events.append("read")
        if events.count("read") == 1:
            raise ModbusTimeoutError("timeout")
        raise IllegalDataAddressError

    async def sleep(seconds):
        events.append(("sleep", seconds))

    dummy_coordinator.modbus.read_input_registers.side_effect = read
    monkeypatch.setattr(asyncio, "sleep", sleep)
    assert (await dummy_coordinator._async_update_data())[patch_registers.name] == -300
    assert events == [("sleep", 0.1), ("sleep", 0.1), "read", "read"]


@pytest.mark.asyncio
async def test_sc2_retry_sleeps_once_after_success(dummy_coordinator, patch_registers, monkeypatch):
    dummy_coordinator.supported_version = 2
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    events = []

    async def read(address, count):
        events.append("read")
        if events.count("read") == 1:
            raise ModbusConnectionError("connection lost")
        return [123]

    async def sleep(seconds):
        events.append(("sleep", seconds))

    dummy_coordinator.modbus.read_input_registers.side_effect = read
    monkeypatch.setattr(asyncio, "sleep", sleep)
    assert (await dummy_coordinator._async_update_data())[patch_registers.name] == 123
    assert events == [("sleep", 0.1), ("sleep", 0.1), "read", "read", ("sleep", 0.3)]


@pytest.mark.asyncio
async def test_poll_rate_slow_reset(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="slow_sensor_reset",
        address=250,
        conf_option=0,
        supported_version=1,
        poll_rate=1,  # SLOW_POLL_GROUP
        poll_time=0,  # reset: <= 0
        reg=1,  # Input
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    data = await dummy_coordinator._async_update_data()
    assert "slow_sensor_reset" in data
    assert dummy_register.poll_time == dummy_coordinator.poll_rate_slow


@pytest.mark.asyncio
async def test_poll_rate_default_reset(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="default_sensor_reset",
        address=350,
        conf_option=0,
        supported_version=1,
        poll_rate=0,  # DEFAULT_POLL_GROUP
        poll_time=0,  # reset: <= 0
        reg=1,  # Input
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    data = await dummy_coordinator._async_update_data()
    assert "default_sensor_reset" in data
    assert dummy_register.poll_time == dummy_coordinator.poll_rate_default


@pytest.mark.asyncio
async def test_skip_disabled_entity(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="disabled_sensor",
        address=500,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])
    entity = DummyEntity(
        "dummy_entry_500_1_disabled_sensor",
        "sensor.disabled_sensor",
        disabled=True,
    )
    dummy_registry = DummyEntityRegistry({entity.entity_id: entity})
    monkeypatch.setattr(er, "async_get", lambda hass: dummy_registry)
    data = await dummy_coordinator._async_update_data()

    assert dummy_register.name not in data
    dummy_coordinator.modbus.read_input_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_skip_disabled_entity_without_config_entry_id(monkeypatch):
    dummy_register = DummyRegister(
        name="disabled_sensor",
        address=500,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr(
        "custom_components.solvis_control.coordinator.REGISTERS", [dummy_register]
    )
    modbus = MagicMock(spec_set=ModbusUnit)
    config_entry = DummyConfigEntry()
    config_entry.runtime_data["modbus"] = modbus
    config_entry.entry_id = ""
    coordinator = object.__new__(SolvisModbusCoordinator)
    coordinator.config_entry = config_entry
    coordinator.hass = MagicMock()
    coordinator.modbus = modbus
    coordinator.supported_version = config_entry.data[DEVICE_VERSION]
    coordinator.poll_rate_high = config_entry.data["poll_rate_high"]
    coordinator.poll_rate_default = config_entry.data["poll_rate_default"]
    coordinator.poll_rate_slow = config_entry.data["poll_rate_slow"]
    coordinator.data = None
    entity = DummyEntity(
        "500_1_disabled_sensor",
        "sensor.disabled_sensor",
        disabled=True,
    )
    dummy_registry = DummyEntityRegistry({entity.entity_id: entity})
    monkeypatch.setattr(er, "async_get", lambda hass: dummy_registry)

    data = await coordinator._async_update_data()

    assert dummy_register.name not in data
    modbus.read_input_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_invalid_non_list_response(dummy_coordinator, monkeypatch):
    dummy_register = DummyRegister(
        name="exception_sensor",
        address=600,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )

    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])

    dummy_coordinator.modbus.read_input_registers.return_value = None

    with pytest.raises(UpdateFailed):
        await dummy_coordinator._async_update_data()


@pytest.mark.asyncio
async def test_illegal_address_response_is_skipped(dummy_coordinator, monkeypatch):
    missing_register = DummyRegister(
        name="analog_out_o6",
        address=33299,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    healthy_register = DummyRegister(
        name="healthy_sensor",
        address=601,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr(
        "custom_components.solvis_control.coordinator.REGISTERS",
        [missing_register, healthy_register],
    )

    async def read_input_registers(address, count):
        if address == 33299:
            raise IllegalDataAddressError
        return [456]

    dummy_coordinator.modbus.read_input_registers = read_input_registers

    data = await dummy_coordinator._async_update_data()

    assert data["analog_out_o6"] == -300
    assert data["healthy_sensor"] == 456


@pytest.mark.asyncio
async def test_known_missing_register_is_skipped_for_sc3_325_firmware(dummy_coordinator, monkeypatch):
    missing_register = DummyRegister(
        name="analog_out_o6",
        address=33299,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    healthy_register = DummyRegister(
        name="healthy_sensor",
        address=602,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr(
        "custom_components.solvis_control.coordinator.REGISTERS",
        [missing_register, healthy_register],
    )
    dummy_coordinator.config_entry.data["VERSIONSC"] = "3.25.17"

    calls = []

    async def read_input_registers(address, count):
        calls.append(address)
        return [789]

    dummy_coordinator.modbus.read_input_registers = read_input_registers

    data = await dummy_coordinator._async_update_data()

    assert data["analog_out_o6"] == -300
    assert data["healthy_sensor"] == 789
    assert calls == [602]


@pytest.mark.asyncio
@pytest.mark.parametrize("value", [-1, 65536, None])
async def test_data_conversion_error(dummy_coordinator, monkeypatch, value):
    dummy_register = DummyRegister(
        name="conversion_error_sensor",
        address=700,
        conf_option=0,
        supported_version=1,
        poll_rate=0,
        poll_time=0,
        reg=1,
        multiplier=1.0,
        absolute_value=False,
        byte_swap=0,
    )
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [dummy_register])

    dummy_coordinator.modbus.read_input_registers.return_value = [value]

    with pytest.raises(UpdateFailed):
        await dummy_coordinator._async_update_data()


@pytest.mark.asyncio
async def test_sc2_shared_connection_not_disconnected(monkeypatch, dummy_coordinator):
    dummy_coordinator.supported_version = 2
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [])

    assert await dummy_coordinator._async_update_data() == {}
    dummy_coordinator.modbus.disconnect.assert_not_awaited()


@pytest.mark.asyncio
async def test_shared_unit_reads_when_not_connected(monkeypatch, dummy_coordinator, patch_registers):
    dummy_coordinator.modbus.connected = False

    data = await dummy_coordinator._async_update_data()
    assert data[patch_registers.name] == 123
    dummy_coordinator.modbus.read_input_registers.assert_awaited_once_with(address=100, count=1)
    dummy_coordinator.modbus.disconnect.assert_not_awaited()


@pytest.mark.asyncio
async def test_sc2_sleep_after_read(monkeypatch, dummy_coordinator, patch_registers):
    # SC2: nach read Sleep(0.3)
    dummy_coordinator.supported_version = 2
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [patch_registers])
    sleeps = []

    async def fake_sleep(sec):
        sleeps.append(sec)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)

    data = await dummy_coordinator._async_update_data()

    assert sleeps == [0.1, 0.1, 0.3]
    assert patch_registers.name in data
    dummy_coordinator.modbus.disconnect.assert_not_awaited()


@pytest.mark.asyncio
async def test_sc2_pause_only_after_successful_reads(monkeypatch, dummy_coordinator):
    dummy_coordinator.supported_version = 2
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    registers = [DummyRegister(f"sensor_{i}", i, 0, 0, poll_rate=2) for i in range(3)]
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", registers)
    events = []

    async def read(address, count):
        events.append(("read", address))
        if address == 1:
            raise IllegalDataAddressError
        return [address]

    async def sleep(seconds):
        events.append(("sleep", seconds))

    dummy_coordinator.modbus.read_input_registers.side_effect = read
    monkeypatch.setattr(asyncio, "sleep", sleep)

    assert await dummy_coordinator._async_update_data() == {"sensor_0": 0, "sensor_1": -300, "sensor_2": 2}
    assert events == [("sleep", 0.1), ("sleep", 0.1), ("read", 0), ("sleep", 0.3), ("read", 1), ("read", 2), ("sleep", 0.3)]


@pytest.mark.asyncio
async def test_async_update_data_calculates_warm_water_power(dummy_coordinator, monkeypatch):
    warm_water_temp = DummyRegister("warm_water_temp_s2", 33025, 0, 1, poll_rate=0, poll_time=0, reg=1, multiplier=0.1)
    cold_water_temp = DummyRegister("cold_water_temp_s15", 33038, 0, 1, poll_rate=0, poll_time=0, reg=1, multiplier=0.1)
    warm_water_volume_flow = DummyRegister("warm_water_volume_flow_s18", 33041, 0, 1, poll_rate=0, poll_time=0, reg=1, multiplier=0.1)
    warm_water_power = DummyRegister("warm_water_power", 33549, 0, 1, poll_rate=2, poll_time=0, reg=2, multiplier=1.0)
    monkeypatch.setattr(
        "custom_components.solvis_control.coordinator.REGISTERS",
        [warm_water_temp, cold_water_temp, warm_water_volume_flow, warm_water_power],
    )

    async def read_registers(address, count):
        values = {
            33025: [500],  # 50.0 °C
            33038: [120],  # 12.0 °C
            33041: [100],  # 10.0 l/min
            33549: [27],   # rounded device value
        }
        return values[address]

    dummy_coordinator.modbus.read_input_registers = read_registers
    dummy_coordinator.modbus.read_holding_registers = read_registers

    data = await dummy_coordinator._async_update_data()

    assert data["warm_water_power"] == pytest.approx(26.51)


@pytest.mark.asyncio
async def test_async_update_data_uses_previous_values_for_warm_water_power(dummy_coordinator, monkeypatch):
    warm_water_power = DummyRegister("warm_water_power", 33549, 0, 1, poll_rate=2, poll_time=0, reg=2, multiplier=1.0)
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [warm_water_power])
    dummy_coordinator.data = {
        "warm_water_temp_s2": 50.0,
        "cold_water_temp_s15": 12.0,
        "warm_water_volume_flow_s18": 10.0,
    }

    async def read_registers(address, count):
        return [27]

    dummy_coordinator.modbus.read_holding_registers = read_registers

    data = await dummy_coordinator._async_update_data()

    assert data["warm_water_power"] == pytest.approx(26.51)


@pytest.mark.asyncio
async def test_async_update_data_keeps_register_warm_water_power_without_inputs(dummy_coordinator, monkeypatch):
    warm_water_power = DummyRegister("warm_water_power", 33549, 0, 1, poll_rate=2, poll_time=0, reg=2, multiplier=1.0)
    monkeypatch.setattr("custom_components.solvis_control.coordinator.REGISTERS", [warm_water_power])

    async def read_registers(address, count):
        return [27]

    dummy_coordinator.modbus.read_holding_registers = read_registers

    data = await dummy_coordinator._async_update_data()

    assert data["warm_water_power"] == 27


@pytest.mark.asyncio
async def test_async_update_data_does_not_emit_warm_water_power_on_sc2(dummy_coordinator, monkeypatch):
    # SC2 devices skip the warm_water_power register (SC3-only), so the coordinator should not add it via derivation.
    dummy_coordinator.config_entry.data[DEVICE_VERSION] = 2
    dummy_coordinator.supported_version = 2

    warm_water_temp = DummyRegister("warm_water_temp_s2", 33025, 0, 0, poll_rate=0, poll_time=0, reg=1, multiplier=0.1)
    cold_water_temp = DummyRegister("cold_water_temp_s15", 33038, 0, 0, poll_rate=0, poll_time=0, reg=1, multiplier=0.1)
    warm_water_volume_flow = DummyRegister("warm_water_volume_flow_s18", 33041, 0, 2, poll_rate=0, poll_time=0, reg=1, multiplier=1.0)
    warm_water_power = DummyRegister("warm_water_power", 33549, 0, 1, poll_rate=2, poll_time=0, reg=2, multiplier=1.0)

    monkeypatch.setattr(
        "custom_components.solvis_control.coordinator.REGISTERS",
        [warm_water_temp, cold_water_temp, warm_water_volume_flow, warm_water_power],
    )

    async def read_registers(address, count):
        values = {
            33025: [500],  # 50.0 °C
            33038: [120],  # 12.0 °C
            33041: [60],   # raw SC2 S18 value (processed in entity layer)
            33549: [27],
        }
        return values[address]

    dummy_coordinator.modbus.read_input_registers = read_registers
    dummy_coordinator.modbus.read_holding_registers = read_registers

    data = await dummy_coordinator._async_update_data()

    assert "warm_water_power" not in data
