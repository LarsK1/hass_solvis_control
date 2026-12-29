"""Diagnostics support for Solvis Device.

Version: v3.0.0-beta # x-release-please-version
"""

import asyncio
from typing import Any

from modbus_connection import (
    ModbusError,
    ModbusExceptionError,
    ModbusTcpParams,
    ModbusUnit,
)

from custom_components.solvis_control.const import REGISTERS
from homeassistant.components.modbus.connection import async_get_temporary_unit
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

REGISTER_TYPE_INPUT = "input"
REGISTER_TYPE_HOLDING = "holding"
REGISTER_TYPE_BOTH = "both"


def convert_formats(raw_uint16: int) -> dict[str, Any]:
    """Convert a 16-bit register value into common representations."""
    value_int16 = raw_uint16 if raw_uint16 < 32768 else raw_uint16 - 65536

    return {
        "raw_uint16": raw_uint16,
        "int16": value_int16,
        "factor10": value_int16 / 10.0,
        "hex": f"0x{raw_uint16:04X}",
        "binary": f"{raw_uint16:016b}",
    }


async def _read_registers(
    client: ModbusUnit,
    register_type: str,
    address: int,
    count: int,
) -> list[int]:
    """Read input or holding registers from the Modbus client."""
    if register_type == REGISTER_TYPE_INPUT:
        return await client.read_input_registers(address=address, count=count)

    return await client.read_holding_registers(address=address, count=count)


def _append_scan_results(
    results: list[dict[str, Any]],
    register_type: str,
    address: int,
    values: list[int],
) -> None:
    """Append successfully read register values to the scan response."""
    for offset, raw_value in enumerate(values):
        results.append(
            {
                "register": address + offset,
                "type": register_type,
                **convert_formats(raw_value),
            }
        )


async def scan_modbus_range(
    hass: HomeAssistant,
    host: str,
    port: int,
    start_address: int,
    end_address: int,
    register_type: str = REGISTER_TYPE_BOTH,
    slave_id: int = 1,
    delay: float = 0.05,
    batch_size: int = 20,
) -> dict[str, Any]:
    """Scan a Modbus register range with batched reads and per-register fallback."""
    if end_address < start_address:
        raise ValueError("end_address must be greater than or equal to start_address")
    if batch_size < 1:
        raise ValueError("batch_size must be greater than zero")

    register_types = []
    if register_type in (REGISTER_TYPE_INPUT, REGISTER_TYPE_BOTH):
        register_types.append(REGISTER_TYPE_INPUT)
    if register_type in (REGISTER_TYPE_HOLDING, REGISTER_TYPE_BOTH):
        register_types.append(REGISTER_TYPE_HOLDING)
    if not register_types:
        raise ValueError(f"Invalid register_type: {register_type}")

    results: dict[str, Any] = {
        "host": host,
        "port": port,
        "slave_id": slave_id,
        "start_address": start_address,
        "end_address": end_address,
        "register_type": register_type,
        "batch_size": batch_size,
        "delay": delay,
        "results": [],
        "errors": [],
    }

    async with async_get_temporary_unit(hass, ModbusTcpParams(host=host, port=port), unit_id=slave_id) as client:
        for current_type in register_types:
            address = start_address

            while address <= end_address:
                count = min(batch_size, end_address - address + 1)

                try:
                    response = await _read_registers(client, current_type, address, count)
                except ModbusError as exc:
                    results["errors"].append(
                        {
                            "type": current_type,
                            "register": address,
                            "count": count,
                            "error": str(exc),
                        }
                    )
                    response = None

                if response:
                    _append_scan_results(results["results"], current_type, address, response)
                else:
                    for single_address in range(address, address + count):
                        try:
                            single_response = await _read_registers(
                                client,
                                current_type,
                                single_address,
                                1,
                            )
                        except ModbusError as exc:
                            results["errors"].append(
                                {
                                    "type": current_type,
                                    "register": single_address,
                                    "count": 1,
                                    "error": str(exc),
                                }
                            )
                            single_response = None

                        if single_response:
                            _append_scan_results(
                                results["results"],
                                current_type,
                                single_address,
                                single_response,
                            )

                        if delay > 0:
                            await asyncio.sleep(delay)

                if response and delay > 0:
                    await asyncio.sleep(delay)

                address += count

    return results


async def scan_modbus_registers(hass: HomeAssistant, host: str, port: int, register_type: int) -> dict[str, Any]:
    """Scan Modbus registers defined in REGISTERS for the given register type and return their values."""
    addresses = sorted({r.address for r in REGISTERS if r.register == register_type})
    result = {}

    async with async_get_temporary_unit(hass, ModbusTcpParams(host=host, port=port), unit_id=1) as client:
        for address in addresses:
            try:
                if register_type == 1:
                    response = await client.read_input_registers(address=address, count=1)
                else:
                    response = await client.read_holding_registers(address=address, count=1)
            except ModbusExceptionError:
                result[f"register_{address}"] = "Error"
                continue
            except ModbusError as exc:
                result["error"] = str(exc)
                continue

            if not response:
                result[f"register_{address}"] = "Error"
            else:
                result[f"register_{address}"] = float(convert_formats(response[0])["int16"])

    return result


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    modbus_data_input = await scan_modbus_registers(hass, entry.data["host"], entry.data["port"], 1)
    modbus_data_holding = await scan_modbus_registers(hass, entry.data["host"], entry.data["port"], 2)

    return {
        "entry_data": entry.data,
        "modbus_data_input": modbus_data_input,
        "modbus_data_holding": modbus_data_holding,
    }


# async def async_get_device_diagnostics(hass: HomeAssistant, entry: ConfigEntry, device: DeviceEntry) -> dict[str, Any]:
#     """Return diagnostics for a device."""
#     appliance = _get_appliance_by_device_id(hass, device.id)
#     return {
#         "details": appliance.raw_data,
#         "data": appliance.data,
#     }
