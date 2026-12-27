"""Exercise the shared connection with a local Modbus TCP peer."""

import asyncio
import struct
from unittest.mock import MagicMock

from modbus_connection import ModbusTcpParams
import pytest

from custom_components.solvis_control.utils.helpers import (
    fetch_modbus_value,
    write_modbus_value,
)
from homeassistant.components.modbus import async_get_unit
from homeassistant.components.modbus.connection import async_get_connection_info


@pytest.mark.asyncio
async def test_shared_connection_reads_writes_and_releases(hass, socket_enabled):
    requests = []
    connections = []

    async def serve(reader, writer):
        connections.append(writer)
        try:
            while True:
                header = await reader.readexactly(7)
                transaction, protocol, length, unit_id = struct.unpack(">HHHB", header)
                pdu = await reader.readexactly(length - 1)
                function, address, value = struct.unpack(">BHH", pdu)
                requests.append((unit_id, function, address, value))
                if function in (3, 4):
                    response = struct.pack(">BBH", function, 2, 0xFFFE)
                else:
                    response = pdu
                writer.write(struct.pack(">HHHB", transaction, protocol, len(response) + 1, unit_id) + response)
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionResetError):
            pass
        finally:
            writer.close()
            await writer.wait_closed()

    server = await asyncio.start_server(serve, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    entry = MagicMock()
    entry.entry_id = "shared-test"
    params = ModbusTcpParams(host="127.0.0.1", port=port)
    release = None
    try:
        unit = async_get_unit(hass, entry, params, unit_id=1)
        release = entry.async_on_unload.call_args.args[0]
        assert await fetch_modbus_value(hass, 10, 1, "127.0.0.1", port) == -2
        assert await write_modbus_value(unit, 20, 42) is True
        assert await write_modbus_value(unit, 21, -2) is True
        assert await write_modbus_value(unit, 22, -32769) is False
        assert await write_modbus_value(unit, 22, 65536) is False
        assert requests == [(1, 4, 10, 1), (1, 6, 20, 42), (1, 6, 21, 0xFFFE)]
        assert len(connections) == 1
        assert async_get_connection_info(hass)[0].units == {"shared-test": [1]}

        await release()
        release = None
        assert async_get_connection_info(hass) == []
    finally:
        if release is not None:
            await release()
        server.close()
        await server.wait_closed()
        for writer in connections:
            writer.close()
            await writer.wait_closed()
