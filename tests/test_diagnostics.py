"""Tests for Solvis Control diagnostics.

Version: v3.0.0-beta # x-release-please-version
"""

from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, call, create_autospec

from modbus_connection import (
    IllegalDataAddressError,
    ModbusConnectionError,
    ModbusError,
    ModbusTcpParams,
    ModbusUnit,
)
import pytest

from custom_components.solvis_control import diagnostics
from custom_components.solvis_control.diagnostics import (
    async_get_config_entry_diagnostics,
    scan_modbus_registers,
)
from homeassistant.components.modbus import connection


@pytest.mark.asyncio
@pytest.mark.parametrize("register_type", [diagnostics.REGISTER_TYPE_INPUT, diagnostics.REGISTER_TYPE_HOLDING])
async def test_read_registers_uses_shared_unit_signature(register_type):
    client = create_autospec(ModbusUnit, instance=True)
    method = client.read_input_registers if register_type == diagnostics.REGISTER_TYPE_INPUT else client.read_holding_registers
    expected = [10, 11]
    method.return_value = expected

    result = await diagnostics._read_registers(client, register_type, 123, 2)
    assert result is expected
    method.assert_awaited_once_with(address=123, count=2)


class DummyClient:
    async def read_input_registers(self, address, count):
        return [address + 10 + offset for offset in range(count)]

    async def read_holding_registers(self, address, count):
        return [address + 20 + offset for offset in range(count)]


class ErrorClient(DummyClient):
    async def read_input_registers(self, address, count):
        raise IllegalDataAddressError


class ErrorReadClient(DummyClient):
    async def read_input_registers(self, address, count):
        raise ModbusConnectionError("Test Modbus failure")


class BatchFallbackClient(DummyClient):
    def __init__(self):
        self.calls = []

    async def read_input_registers(self, address, count):
        self.calls.append((address, count))
        if count > 1:
            raise ModbusError("batch failed")

        return [address + 100]


def patch_temporary_unit(monkeypatch, client):
    @asynccontextmanager
    async def temporary_unit(hass, params, unit_id):
        yield client

    factory = Mock(side_effect=temporary_unit)
    monkeypatch.setattr(diagnostics, "async_get_temporary_unit", factory)
    return factory


@pytest.mark.asyncio
async def test_scan_modbus_registers_input(monkeypatch):
    TestField = type("TestField", (), {})()
    TestField.address = 100
    TestField.register = 1

    monkeypatch.setattr("custom_components.solvis_control.diagnostics.REGISTERS", [TestField])
    factory = patch_temporary_unit(monkeypatch, DummyClient())
    hass = object()

    result = await scan_modbus_registers(hass, "127.0.0.1", 502, 1)

    assert "register_100" in result
    assert result["register_100"] == 110.0
    factory.assert_called_once_with(hass, ModbusTcpParams(host="127.0.0.1", port=502), unit_id=1)


@pytest.mark.asyncio
async def test_scan_modbus_registers_holding(monkeypatch):
    TestField = type("TestField", (), {})()
    TestField.address = 200
    TestField.register = 2

    monkeypatch.setattr("custom_components.solvis_control.diagnostics.REGISTERS", [TestField])
    patch_temporary_unit(monkeypatch, DummyClient())

    result = await scan_modbus_registers(None, "127.0.0.1", 502, 2)

    assert "register_200" in result
    assert result["register_200"] == 220.0


@pytest.mark.asyncio
async def test_scan_modbus_registers_error(monkeypatch):
    TestField = type("TestField", (), {})()
    TestField.address = 300
    TestField.register = 1
    monkeypatch.setattr("custom_components.solvis_control.diagnostics.REGISTERS", [TestField])
    patch_temporary_unit(monkeypatch, ErrorClient())

    result = await scan_modbus_registers(None, "127.0.0.1", 502, 1)

    assert result.get("register_300") == "Error"


@pytest.mark.asyncio
async def test_scan_modbus_registers_empty_response_is_error(monkeypatch):
    monkeypatch.setattr(
        diagnostics,
        "REGISTERS",
        [SimpleNamespace(address=301, register=1)],
    )
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.return_value = []
    patch_temporary_unit(monkeypatch, unit)

    assert await scan_modbus_registers(None, "host", 502, 1) == {"register_301": "Error"}

    unit.read_input_registers.assert_awaited_once_with(address=301, count=1)


@pytest.mark.asyncio
async def test_async_get_config_entry_diagnostics(monkeypatch):
    TestFieldInput = type("TestFieldInput", (), {})()
    TestFieldInput.address = 400
    TestFieldInput.register = 1
    TestFieldHolding = type("TestFieldHolding", (), {})()
    TestFieldHolding.address = 500
    TestFieldHolding.register = 2

    monkeypatch.setattr("custom_components.solvis_control.diagnostics.REGISTERS", [TestFieldInput, TestFieldHolding])
    factory = patch_temporary_unit(monkeypatch, DummyClient())

    class DummyEntry:
        data = {
            "host": "127.0.0.1",
            "port": 502,
            "name": "TestEntry",
        }

    entry = DummyEntry()
    hass = object()
    diag = await async_get_config_entry_diagnostics(hass, entry)

    assert "entry_data" in diag
    assert "modbus_data_input" in diag
    assert "modbus_data_holding" in diag
    assert diag["modbus_data_input"].get("register_400") == 410.0
    assert diag["modbus_data_holding"].get("register_500") == 520.0
    assert diag["entry_data"] == entry.data
    assert factory.call_args_list == [call(hass, ModbusTcpParams(host="127.0.0.1", port=502), unit_id=1)] * 2


async def test_scan_modbus_registers_modbus_exception(monkeypatch):
    """Test that scan_modbus_registers captures a ModbusError and returns an error."""
    patch_temporary_unit(monkeypatch, ErrorReadClient())
    result = await scan_modbus_registers(None, "127.0.0.1", 502, 1)

    assert "error" in result
    assert "Test Modbus failure" in result["error"]


@pytest.mark.asyncio
async def test_scan_modbus_range_input_batch(monkeypatch):
    factory = patch_temporary_unit(monkeypatch, DummyClient())
    hass = object()

    result = await diagnostics.scan_modbus_range(
        hass,
        "127.0.0.1",
        502,
        100,
        102,
        register_type=diagnostics.REGISTER_TYPE_INPUT,
        batch_size=3,
        delay=0,
    )

    assert result["results"] == [
        {
            "register": 100,
            "type": "input",
            "raw_uint16": 110,
            "int16": 110,
            "factor10": 11.0,
            "hex": "0x006E",
            "binary": "0000000001101110",
        },
        {
            "register": 101,
            "type": "input",
            "raw_uint16": 111,
            "int16": 111,
            "factor10": 11.1,
            "hex": "0x006F",
            "binary": "0000000001101111",
        },
        {
            "register": 102,
            "type": "input",
            "raw_uint16": 112,
            "int16": 112,
            "factor10": 11.2,
            "hex": "0x0070",
            "binary": "0000000001110000",
        },
    ]
    assert result["errors"] == []
    factory.assert_called_once_with(hass, ModbusTcpParams(host="127.0.0.1", port=502), unit_id=1)


@pytest.mark.asyncio
async def test_scan_modbus_range_falls_back_to_single_reads(monkeypatch):
    client = BatchFallbackClient()
    factory = patch_temporary_unit(monkeypatch, client)
    hass = object()

    result = await diagnostics.scan_modbus_range(
        hass,
        "127.0.0.1",
        502,
        5,
        7,
        register_type=diagnostics.REGISTER_TYPE_INPUT,
        batch_size=3,
        delay=0,
        slave_id=7,
    )

    assert [item["register"] for item in result["results"]] == [5, 6, 7]
    assert [item["raw_uint16"] for item in result["results"]] == [105, 106, 107]
    assert client.calls == [(5, 3), (5, 1), (6, 1), (7, 1)]
    assert result["errors"] == [{"type": "input", "register": 5, "count": 3, "error": "batch failed"}]
    factory.assert_called_once_with(hass, ModbusTcpParams(host="127.0.0.1", port=502), unit_id=7)


@pytest.mark.parametrize(("raw", "expected"), [(0, 0), (32767, 32767), (32768, -32768), (65535, -1)])
async def test_signed_values_in_diagnostics_and_range(monkeypatch, raw, expected):
    monkeypatch.setattr(diagnostics, "REGISTERS", [SimpleNamespace(address=10, register=1)])
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.return_value = [raw]
    patch_temporary_unit(monkeypatch, unit)

    registers = await scan_modbus_registers(None, "host", 502, 1)
    scan = await diagnostics.scan_modbus_range(None, "host", 502, 10, 10, register_type="input", delay=0)

    assert registers == {"register_10": float(expected)}
    assert scan["results"] == [{"register": 10, "type": "input", **diagnostics.convert_formats(raw)}]
    assert scan["results"][0]["int16"] == expected
    assert scan["results"][0]["factor10"] == expected / 10


async def test_range_both_types_batches_and_delays(monkeypatch):
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.side_effect = [[0, 65535], [32768]]
    unit.read_holding_registers.side_effect = [[2, 3], [4]]
    factory = patch_temporary_unit(monkeypatch, unit)
    sleep = AsyncMock()
    monkeypatch.setattr(diagnostics.asyncio, "sleep", sleep)
    hass = object()

    result = await diagnostics.scan_modbus_range(hass, "example", 1502, 10, 12, slave_id=0, batch_size=2, delay=0.25)

    assert [(item["type"], item["register"], item["int16"]) for item in result["results"]] == [
        ("input", 10, 0), ("input", 11, -1), ("input", 12, -32768),
        ("holding", 10, 2), ("holding", 11, 3), ("holding", 12, 4),
    ]
    assert result["errors"] == []
    assert unit.read_input_registers.await_args_list == [call(address=10, count=2), call(address=12, count=1)]
    assert unit.read_holding_registers.await_args_list == [call(address=10, count=2), call(address=12, count=1)]
    assert sleep.await_args_list == [call(0.25)] * 4
    factory.assert_called_once_with(hass, ModbusTcpParams(host="example", port=1502), unit_id=0)


async def test_range_batch_and_single_errors_and_fallback_delays(monkeypatch):
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_holding_registers.side_effect = [ModbusError("batch"), [65535], ModbusConnectionError("single")]
    patch_temporary_unit(monkeypatch, unit)
    sleep = AsyncMock()
    monkeypatch.setattr(diagnostics.asyncio, "sleep", sleep)

    result = await diagnostics.scan_modbus_range(None, "host", 502, 8, 9, register_type="holding", batch_size=2, delay=0.2)

    assert [(item["register"], item["int16"]) for item in result["results"]] == [(8, -1)]
    assert result["errors"] == [
        {"type": "holding", "register": 8, "count": 2, "error": "batch"},
        {"type": "holding", "register": 9, "count": 1, "error": "single"},
    ]
    assert unit.read_holding_registers.await_args_list == [call(address=8, count=2), call(address=8, count=1), call(address=9, count=1)]
    assert sleep.await_args_list == [call(0.2)] * 2


async def test_range_empty_batch_falls_back_without_error(monkeypatch):
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.side_effect = [[], [10], []]
    patch_temporary_unit(monkeypatch, unit)
    sleep = AsyncMock()
    monkeypatch.setattr(diagnostics.asyncio, "sleep", sleep)

    result = await diagnostics.scan_modbus_range(None, "host", 502, 1, 2, register_type="input", batch_size=2, delay=0)

    assert [(item["register"], item["raw_uint16"]) for item in result["results"]] == [(1, 10)]
    assert result["errors"] == []
    assert unit.read_input_registers.await_args_list == [call(address=1, count=2), call(address=1, count=1), call(address=2, count=1)]
    sleep.assert_not_awaited()


async def test_scan_registers_continues_after_modbus_error(monkeypatch):
    monkeypatch.setattr(diagnostics, "REGISTERS", [SimpleNamespace(address=11, register=1), SimpleNamespace(address=10, register=1)])
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.side_effect = [ModbusError("bad register"), [65535]]
    patch_temporary_unit(monkeypatch, unit)

    result = await scan_modbus_registers(None, "host", 502, 1)

    assert result == {"error": "bad register", "register_11": -1.0}
    assert unit.read_input_registers.await_args_list == [call(address=10, count=1), call(address=11, count=1)]


@pytest.mark.parametrize("kwargs", [{"start_address": 2, "end_address": 1}, {"register_type": "invalid"}, {"batch_size": 0}])
async def test_scan_range_rejects_invalid_input_before_acquiring_unit(monkeypatch, kwargs):
    factory = patch_temporary_unit(monkeypatch, DummyClient())
    args = {"start_address": 1, "end_address": 2, **kwargs}
    with pytest.raises(ValueError):
        await diagnostics.scan_modbus_range(None, "host", 502, **args)
    factory.assert_not_called()


async def test_diagnostics_share_existing_home_assistant_connection(hass, monkeypatch):
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.return_value = [42]
    unit.read_holding_registers.return_value = [65535]
    shared = Mock(for_unit=Mock(return_value=unit), close=AsyncMock(), connected=True)
    constructor = Mock(return_value=shared)
    monkeypatch.setattr(connection, "ModbusConnection", constructor)
    monkeypatch.setattr(diagnostics, "REGISTERS", [SimpleNamespace(address=10, register=1), SimpleNamespace(address=20, register=2)])
    entry = SimpleNamespace(entry_id="existing", async_on_unload=Mock())
    params = ModbusTcpParams(host="shared", port=1502)
    assert connection.async_get_unit(hass, entry, params, 1) is unit

    result = await async_get_config_entry_diagnostics(hass, SimpleNamespace(data={"host": "shared", "port": 1502}))
    scan = await diagnostics.scan_modbus_range(hass, "shared", 1502, 10, 10, register_type="input", slave_id=7, delay=0)

    assert result["modbus_data_input"] == {"register_10": 42.0}
    assert result["modbus_data_holding"] == {"register_20": -1.0}
    assert scan["results"][0]["raw_uint16"] == 42
    constructor.assert_called_once_with(params)
    assert shared.for_unit.call_args_list == [call(1), call(1), call(1), call(7)]
    shared.close.assert_not_awaited()
    await entry.async_on_unload.call_args.args[0]()
    shared.close.assert_awaited_once()


async def test_temporary_connection_released_after_unexpected_error(hass, monkeypatch):
    unit = create_autospec(ModbusUnit, instance=True)
    unit.read_input_registers.side_effect = RuntimeError("unexpected")
    shared = Mock(for_unit=Mock(return_value=unit), close=AsyncMock(), connected=True)
    monkeypatch.setattr(connection, "ModbusConnection", Mock(return_value=shared))

    with pytest.raises(RuntimeError, match="unexpected"):
        await diagnostics.scan_modbus_range(hass, "temporary", 502, 1, 1, register_type="input", delay=0)

    shared.close.assert_awaited_once()
    assert not connection.async_get_connection_info(hass)
