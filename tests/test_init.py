"""Tests for Solvis Control Init.

Version: v3.0.0-beta # x-release-please-version
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

import custom_components.solvis_control as solvis_init
from custom_components.solvis_control import (
    SERVICE_SCAN_MODBUS_RANGE,
    async_migrate_entry,
    async_setup_entry,
    async_unload_entry,
    options_update_listener,
)
from custom_components.solvis_control.const import (
    CONF_HOST,
    CONF_HKR1_NAME,
    CONF_HKR2_NAME,
    CONF_HKR3_NAME,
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
    CONF_PORT,
    CONF_SYSTEM_PRODUCTS,
    DATA_COORDINATOR,
    DEVICE_VERSION,
    DOMAIN,
    POLL_RATE_DEFAULT,
    POLL_RATE_HIGH,
    POLL_RATE_SLOW,
)
from custom_components.solvis_control.coordinator import SolvisModbusCoordinator
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryNotReady,
    ConfigEntryState,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import event


def dummy_update_entry(entry, **kwargs):
    if "data" in kwargs:
        entry.data = kwargs["data"]
    for key, value in kwargs.items():
        setattr(entry, key, value)
    return True


async def fake_migrate(hass, entry):
    return True


async def fake_migrate_fail(hass, entry):
    return False


@pytest.fixture
def extended_config_entry(mock_config_entry) -> ConfigEntry:
    mock_config_entry.entry_id = "test_entry"
    mock_config_entry.data.update(
        {
            CONF_HOST: "127.0.0.1",
            CONF_PORT: 502,
            DEVICE_VERSION: 1,  # SC3
            POLL_RATE_DEFAULT: 30,
            POLL_RATE_SLOW: 300,
            POLL_RATE_HIGH: 10,
        }
    )

    mock_config_entry.data[CONF_OPTION_13] = "SolvisBen Solo"
    mock_config_entry.version = 1
    mock_config_entry.minor_version = 2
    mock_config_entry.options = {}

    mock_config_entry.add_update_listener = lambda listener: lambda: None
    return mock_config_entry


# # # Tests for async_setup_entry # # #


@pytest.mark.asyncio
async def test_async_setup_entry(hass, extended_config_entry, monkeypatch):
    """Test async_setup_entry sets up the integration data correctly."""

    async def dummy_forward(*args, **kwargs):
        return True

    monkeypatch.setattr(hass.config_entries, "async_forward_entry_setups", dummy_forward)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)

    fake_client = AsyncMock()
    get_unit = MagicMock(return_value=fake_client)
    monkeypatch.setattr(solvis_init, "async_get_unit", get_unit)

    async def dummy_first_refresh(self):
        return

    monkeypatch.setattr(SolvisModbusCoordinator, "async_config_entry_first_refresh", dummy_first_refresh)

    result = await async_setup_entry(hass, extended_config_entry)
    assert result is True
    assert DOMAIN in hass.data
    assert extended_config_entry.entry_id in hass.data[DOMAIN]
    assert extended_config_entry.runtime_data["modbus"] is fake_client
    assert get_unit.call_args.args[0:2] == (hass, extended_config_entry)
    assert get_unit.call_args.args[2].host == "127.0.0.1"
    assert get_unit.call_args.args[2].port == 502
    assert get_unit.call_args.kwargs["unit_id"] == 1


@pytest.mark.asyncio
async def test_setup_entry_merges_options_into_data(hass, extended_config_entry, monkeypatch):
    """Options saved while the update listener was not registered are merged into data before connecting."""
    extended_config_entry.options = {CONF_HOST: "192.168.1.54", CONF_PORT: 502}

    monkeypatch.setattr("custom_components.solvis_control.async_migrate_entry", fake_migrate)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)

    used_hosts = []
    fake_client = AsyncMock()
    def fake_get_unit(hass, entry, params, unit_id):
        used_hosts.append(params.host)
        return fake_client

    monkeypatch.setattr(solvis_init, "async_get_unit", fake_get_unit)

    async def failed_refresh(self):
        raise ConfigEntryNotReady("offline")

    monkeypatch.setattr(SolvisModbusCoordinator, "async_config_entry_first_refresh", failed_refresh)

    with pytest.raises(ConfigEntryNotReady):
        await async_setup_entry(hass, extended_config_entry)

    assert extended_config_entry.data[CONF_HOST] == "192.168.1.54"
    assert used_hosts == ["192.168.1.54"]


@pytest.mark.asyncio
async def test_setup_entry_missing_host(hass, extended_config_entry, monkeypatch):
    """Test async_setup_entry returns False if CONF_HOST is missing."""
    extended_config_entry.data.pop(CONF_HOST, None)

    monkeypatch.setattr(hass.config_entries, "async_forward_entry_setups", lambda *args, **kwargs: True)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    monkeypatch.setattr("custom_components.solvis_control.async_migrate_entry", fake_migrate)

    result = await async_setup_entry(hass, extended_config_entry)

    assert result is False


@pytest.mark.asyncio
async def test_setup_entry_missing_port(hass, extended_config_entry, monkeypatch):
    """Test async_setup_entry returns False if CONF_PORT is missing."""
    extended_config_entry.data.pop(CONF_PORT, None)

    monkeypatch.setattr(hass.config_entries, "async_forward_entry_setups", lambda *args, **kwargs: True)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    monkeypatch.setattr("custom_components.solvis_control.async_migrate_entry", fake_migrate)

    result = await async_setup_entry(hass, extended_config_entry)

    assert result is False


@pytest.mark.asyncio
async def test_setup_entry_migration_failure(hass, extended_config_entry, monkeypatch):
    """Test async_setup_entry returns False if async_migrate_entry fails."""
    monkeypatch.setattr("custom_components.solvis_control.async_migrate_entry", fake_migrate_fail)
    result = await async_setup_entry(hass, extended_config_entry)

    assert result is False


@pytest.mark.asyncio
async def test_setup_entry_first_refresh_failure_raises_not_ready(hass, extended_config_entry, monkeypatch):
    """A failed first refresh leaves the config entry in retry state."""
    monkeypatch.setattr(
        "custom_components.solvis_control.async_migrate_entry",
        lambda hass, entry: asyncio.sleep(0, result=True),
    )
    monkeypatch.setattr(solvis_init, "async_get_unit", MagicMock(return_value=AsyncMock()))
    monkeypatch.setattr(SolvisModbusCoordinator, "async_config_entry_first_refresh", AsyncMock(side_effect=ConfigEntryNotReady("offline")))
    with pytest.raises(ConfigEntryNotReady):
        await async_setup_entry(hass, extended_config_entry)


@pytest.mark.asyncio
async def test_setup_entry_shared_connection_conflict(hass, extended_config_entry, monkeypatch):
    """A conflict from Home Assistant's shared connection manager is propagated."""
    monkeypatch.setattr(
        "custom_components.solvis_control.async_migrate_entry",
        lambda hass, entry: asyncio.sleep(0, result=True),
    )
    monkeypatch.setattr(solvis_init, "async_get_unit", MagicMock(side_effect=HomeAssistantError("connection settings conflict")))
    with pytest.raises(HomeAssistantError, match="connection settings conflict"):
        await async_setup_entry(hass, extended_config_entry)


# # # Tests for async_unload_entry # # #


@pytest.mark.asyncio
async def test_async_unload_entry(hass, extended_config_entry, monkeypatch):
    """Test async_unload_entry."""

    hass.data.setdefault(DOMAIN, {})[extended_config_entry.entry_id] = {}

    client = AsyncMock()
    client.close = MagicMock()
    extended_config_entry.runtime_data = {"modbus": client}

    async def dummy_unload(*args, **kwargs):
        return True

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", dummy_unload)
    result = await async_unload_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.entry_id not in hass.data[DOMAIN]
    client.close.assert_not_called()


@pytest.mark.asyncio
async def test_async_unload_entry_failure(hass, extended_config_entry, monkeypatch):
    """Test async_unload_entry does not remove the entry from hass.data if unload fails."""

    hass.data.setdefault(DOMAIN, {})[extended_config_entry.entry_id] = {}

    client = AsyncMock()
    client.close = lambda: None
    extended_config_entry.runtime_data = {"modbus": client}

    async def dummy_unload_fail(*args, **kwargs):
        return False

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", dummy_unload_fail)
    result = await async_unload_entry(hass, extended_config_entry)

    assert result is False
    assert extended_config_entry.entry_id in hass.data[DOMAIN]


@pytest.mark.asyncio
async def test_unload_failure_keeps_shared_connection(hass, extended_config_entry, monkeypatch):
    """A failed unload keeps the entry and does not close the shared connection."""
    hass.data.setdefault(DOMAIN, {})[extended_config_entry.entry_id] = {}
    client = AsyncMock()

    client.close = MagicMock()
    extended_config_entry.runtime_data = {"modbus": client}

    async def dummy_unload_platforms(entry, platforms):
        return False

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", dummy_unload_platforms)

    result = await async_unload_entry(hass, extended_config_entry)

    assert result is False
    assert extended_config_entry.entry_id in hass.data[DOMAIN]
    client.close.assert_not_called()


@pytest.mark.asyncio
async def test_scan_modbus_range_service_registered_and_removed(hass, extended_config_entry, monkeypatch):
    """Test the wide range scan service is registered and removed with the entry lifecycle."""

    async def dummy_forward(*args, **kwargs):
        return True

    monkeypatch.setattr(hass.config_entries, "async_forward_entry_setups", dummy_forward)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)

    fake_client = AsyncMock()
    fake_client.close = lambda: None
    monkeypatch.setattr(solvis_init, "async_get_unit", MagicMock(return_value=fake_client))

    async def dummy_first_refresh(self):
        return

    monkeypatch.setattr(SolvisModbusCoordinator, "async_config_entry_first_refresh", dummy_first_refresh)
    monkeypatch.setattr(
        solvis_init,
        "scan_modbus_range",
        AsyncMock(return_value={"results": [{"register": 10}], "errors": []}),
    )
    monkeypatch.setattr(solvis_init, "_resolve_scan_entry", lambda hass, entry_id: extended_config_entry)

    assert await async_setup_entry(hass, extended_config_entry) is True
    assert hass.services.has_service(DOMAIN, SERVICE_SCAN_MODBUS_RANGE)

    response = await hass.services.async_call(
        DOMAIN,
        SERVICE_SCAN_MODBUS_RANGE,
        {"start_address": 10, "end_address": 12},
        blocking=True,
        return_response=True,
    )

    assert response["config_entry_id"] == extended_config_entry.entry_id
    assert response["results"] == [{"register": 10}]

    async def dummy_unload(*args, **kwargs):
        return True

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", dummy_unload)
    assert await async_unload_entry(hass, extended_config_entry) is True
    assert not hass.services.has_service(DOMAIN, SERVICE_SCAN_MODBUS_RANGE)


def test_resolve_scan_entry_requires_config_entry_id_for_multiple_entries():
    """Test resolving the scan target fails clearly when multiple entries exist."""

    hass = MagicMock()
    entry_one = MagicMock(spec=ConfigEntry)
    entry_two = MagicMock(spec=ConfigEntry)
    hass.config_entries.async_entries.return_value = [entry_one, entry_two]

    with pytest.raises(HomeAssistantError):
        solvis_init._resolve_scan_entry(hass, None)


def test_resolve_scan_entry_handles_missing_and_explicit_targets():
    hass = MagicMock()
    hass.config_entries.async_entries.return_value = []

    with pytest.raises(HomeAssistantError, match="No Solvis Control config entry"):
        solvis_init._resolve_scan_entry(hass, None)

    entry_one = MagicMock(entry_id="one")
    entry_two = MagicMock(entry_id="two")
    hass.config_entries.async_entries.return_value = [entry_one, entry_two]
    assert solvis_init._resolve_scan_entry(hass, "two") is entry_two

    with pytest.raises(HomeAssistantError, match="not found"):
        solvis_init._resolve_scan_entry(hass, "missing")

    hass.config_entries.async_entries.return_value = [entry_one]
    assert solvis_init._resolve_scan_entry(hass, None) is entry_one


def test_register_scan_service_does_not_replace_existing_service():
    hass = MagicMock()
    hass.services.has_service.return_value = True

    solvis_init._register_scan_service(hass)

    hass.services.has_service.assert_called_once_with(DOMAIN, SERVICE_SCAN_MODBUS_RANGE)
    hass.services.async_register.assert_not_called()


@pytest.mark.asyncio
async def test_scan_service_rejects_reversed_address_range(monkeypatch):
    hass = MagicMock()
    hass.services.has_service.return_value = False
    entry = MagicMock()
    monkeypatch.setattr(solvis_init, "_resolve_scan_entry", lambda hass, entry_id: entry)
    solvis_init._register_scan_service(hass)
    handler = hass.services.async_register.call_args.args[2]

    with pytest.raises(HomeAssistantError, match="end_address must be greater"):
        await handler(
            MagicMock(
                data={
                    "start_address": 20,
                    "end_address": 10,
                    "register_type": "both",
                    "slave_id": 1,
                    "delay": 0.05,
                    "batch_size": 20,
                }
            )
        )


def test_remove_scan_service_keeps_service_while_entry_is_loaded():
    hass = MagicMock()
    hass.data = {DOMAIN: {"entry": {}}}

    solvis_init._remove_scan_service_if_unused(hass)

    hass.services.has_service.assert_not_called()
    hass.services.async_remove.assert_not_called()


def test_remove_scan_service_does_not_remove_absent_service():
    hass = MagicMock()
    hass.data = {}
    hass.services.has_service.return_value = False

    solvis_init._remove_scan_service_if_unused(hass)

    hass.services.has_service.assert_called_once_with(DOMAIN, SERVICE_SCAN_MODBUS_RANGE)
    hass.services.async_remove.assert_not_called()


# # # Tests for async_migrate_entry # # #


@pytest.mark.asyncio
async def test_async_migrate_entry(hass, extended_config_entry, monkeypatch):
    """Test async_migrate_entry aktualisiert den ConfigEntry korrekt."""

    update_kwargs = {}

    def dummy_update_entry(entry, **kwargs):
        update_kwargs.update(kwargs)
        return True

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)

    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert "version" in update_kwargs
    assert update_kwargs["version"] == 3
    assert update_kwargs["minor_version"] == 0

    data = extended_config_entry.data

    assert POLL_RATE_DEFAULT in data
    assert POLL_RATE_SLOW in data
    assert POLL_RATE_HIGH in data


@pytest.mark.asyncio
async def test_migrate_branch_1(hass, extended_config_entry, monkeypatch):
    """Test migration for version 1 with minor_version < 3."""
    extended_config_entry.version = 1
    extended_config_entry.minor_version = 1  # < 3

    for key in [CONF_OPTION_1, CONF_OPTION_2, CONF_OPTION_3, CONF_OPTION_4, DEVICE_VERSION]:
        extended_config_entry.data.pop(key, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert extended_config_entry.data.get(DEVICE_VERSION) == "SC3"
    for key in [CONF_OPTION_1, CONF_OPTION_2, CONF_OPTION_3, CONF_OPTION_4]:
        assert key in extended_config_entry.data


@pytest.mark.asyncio
async def test_migrate_branch_2(hass, extended_config_entry, monkeypatch):
    """Test migration for version 1 with minor_version between 3 and 4."""
    extended_config_entry.version = 1
    extended_config_entry.minor_version = 3  # < 4

    for key in [POLL_RATE_DEFAULT, POLL_RATE_SLOW]:
        extended_config_entry.data.pop(key, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert extended_config_entry.data.get(POLL_RATE_DEFAULT) == 30
    assert extended_config_entry.data.get(POLL_RATE_SLOW) == 300


@pytest.mark.asyncio
async def test_migrate_branch_3(hass, extended_config_entry, monkeypatch):
    """Test migration for version 1 with minor_version == 4 (migrate to version 2, minor 0)."""
    extended_config_entry.version = 1
    extended_config_entry.minor_version = 4

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0


@pytest.mark.asyncio
async def test_migrate_branch_4(hass, extended_config_entry, monkeypatch):
    """Test migration for version 2 with minor_version == 0 (set to 1 and add CONF_OPTION_5)."""
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 0
    extended_config_entry.data.pop(CONF_OPTION_5, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert CONF_OPTION_5 in extended_config_entry.data


@pytest.mark.asyncio
async def test_migrate_branch_5(hass, extended_config_entry, monkeypatch):
    """Test migration for version 2 with minor_version == 1 (set to 2 and add CONF_OPTION_6, CONF_OPTION_7, POLL_RATE_HIGH)."""
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 1

    for key in [CONF_OPTION_6, CONF_OPTION_7, POLL_RATE_HIGH]:
        extended_config_entry.data.pop(key, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    for key in [CONF_OPTION_6, CONF_OPTION_7]:
        assert key in extended_config_entry.data
    assert extended_config_entry.data.get(POLL_RATE_HIGH) == 10


@pytest.mark.asyncio
async def test_migrate_branch_6(hass, extended_config_entry, monkeypatch):
    """Test migration for version 2 with minor_version == 2 (set to 3 and add CONF_OPTION_8)."""
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 2
    extended_config_entry.data.pop(CONF_OPTION_8, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert CONF_OPTION_8 in extended_config_entry.data


@pytest.mark.asyncio
async def test_migrate_all_missing_to_defaults(hass, extended_config_entry, monkeypatch):
    """Test that missing option keys are set to defaults in migration."""

    extended_config_entry.data.clear()

    extended_config_entry.version = 1
    extended_config_entry.minor_version = 1

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0

    assert extended_config_entry.data.get(CONF_OPTION_1) is False
    assert extended_config_entry.data.get(CONF_OPTION_2) is False
    assert extended_config_entry.data.get(CONF_OPTION_3) is False
    assert extended_config_entry.data.get(CONF_OPTION_4) is False
    assert extended_config_entry.data.get(CONF_OPTION_5) is False
    assert extended_config_entry.data.get(CONF_OPTION_6) is False
    assert extended_config_entry.data.get(CONF_OPTION_7) is False
    assert extended_config_entry.data.get(CONF_OPTION_8) is False
    assert extended_config_entry.data.get(CONF_OPTION_9) is False
    assert extended_config_entry.data.get(CONF_OPTION_10) is False
    assert extended_config_entry.data.get(CONF_OPTION_11) is False
    assert extended_config_entry.data.get(CONF_OPTION_12) is False
    assert extended_config_entry.data.get(CONF_OPTION_13) is None
    assert extended_config_entry.data.get(CONF_SYSTEM_PRODUCTS) == []
    assert extended_config_entry.data.get(DEVICE_VERSION) == "SC3"


@pytest.mark.asyncio
async def test_migrate_version_2_6_adds_empty_product_selection(hass, extended_config_entry, monkeypatch):
    """Test migration from version 2.6 adds an empty product selection."""
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 6
    extended_config_entry.data.pop(CONF_SYSTEM_PRODUCTS, None)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert extended_config_entry.data[CONF_SYSTEM_PRODUCTS] == []


@pytest.mark.asyncio
async def test_migrate_version_2_6_preserves_product_selection(hass, extended_config_entry, monkeypatch):
    """Test migration from version 2.6 preserves selected products."""
    selected_products = ["solvis_max", "solvis_tim_6kw"]
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 6
    extended_config_entry.data[CONF_SYSTEM_PRODUCTS] = selected_products

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert extended_config_entry.data[CONF_SYSTEM_PRODUCTS] == selected_products


@pytest.mark.asyncio
async def test_migrate_version_2_5_preserves_hkr_names(hass, extended_config_entry, monkeypatch):
    """Test migration from version 2.5 keeps configured heating circuit names."""
    names = {
        CONF_HKR1_NAME: "Ground floor",
        CONF_HKR2_NAME: "First floor",
        CONF_HKR3_NAME: "Guest room",
    }
    extended_config_entry.version = 2
    extended_config_entry.minor_version = 5
    extended_config_entry.data.update(names)

    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)
    result = await async_migrate_entry(hass, extended_config_entry)

    assert result is True
    assert extended_config_entry.version == 3
    assert extended_config_entry.minor_version == 0
    assert {key: extended_config_entry.data[key] for key in names} == names


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("option", "expected"),
    [
        (CONF_OPTION_1, False),
        (CONF_OPTION_2, False),
        (CONF_OPTION_3, False),
        (CONF_OPTION_4, False),
        (CONF_OPTION_5, False),
        (CONF_OPTION_6, False),
        (CONF_OPTION_7, False),
        (CONF_OPTION_8, False),
        (CONF_OPTION_9, False),
        (CONF_OPTION_10, False),
        (CONF_OPTION_11, False),
        (CONF_OPTION_12, False),
        (CONF_OPTION_13, None),
    ],
)
async def test_migrate_one_missing(hass, extended_config_entry, monkeypatch, option, expected):
    """Test that if a given option is missing in new_data, the migration sets it to its default value."""
    extended_config_entry.data = dict(extended_config_entry.data)
    extended_config_entry.data.pop(option, None)

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", lambda entry, platforms: True)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", dummy_update_entry)

    await async_migrate_entry(hass, extended_config_entry)
    assert extended_config_entry.data.get(option) == expected


DEFAULTS = {
    CONF_OPTION_1: False,
    CONF_OPTION_2: False,
    CONF_OPTION_3: False,
    CONF_OPTION_4: False,
    CONF_OPTION_5: False,
    CONF_OPTION_6: False,
    CONF_OPTION_7: False,
    CONF_OPTION_8: False,
    CONF_OPTION_9: False,
    CONF_OPTION_10: False,
    CONF_OPTION_11: False,
    CONF_OPTION_12: False,
    CONF_OPTION_13: None,
}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "present_option",
    [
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
    ],
)
async def test_migrate_only_one_present(hass, extended_config_entry, monkeypatch, present_option):
    new_data = {
        CONF_HOST: "127.0.0.1",
        CONF_NAME: "TestDevice",
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
        POLL_RATE_HIGH: 10,
        DEVICE_VERSION: "SC3",
    }

    custom_value = not DEFAULTS[present_option]
    new_data[present_option] = custom_value
    extended_config_entry.data = new_data

    captured_data = {}

    def capture_update_entry(entry, **kwargs):
        nonlocal captured_data
        if "data" in kwargs:
            captured_data = kwargs["data"]
            entry.data = kwargs["data"]
        return True

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", lambda entry, platforms: True)
    monkeypatch.setattr(hass.config_entries, "async_update_entry", capture_update_entry)

    await async_migrate_entry(hass, extended_config_entry)

    for option, default in DEFAULTS.items():
        if present_option in {CONF_OPTION_9, CONF_OPTION_10, CONF_OPTION_11, CONF_OPTION_12}:
            expected = default
        elif (present_option == CONF_OPTION_6 and option in {CONF_OPTION_9, CONF_OPTION_11}) or (present_option == CONF_OPTION_7 and option in {CONF_OPTION_10, CONF_OPTION_12}) or option == present_option:
            expected = custom_value
        else:
            expected = default
        assert captured_data.get(option) == expected, f"For option {option}: expected {expected}, got {captured_data.get(option)}"


# # # Tests for options_update_listener # # #


class FakeEntries:
    def __init__(self, entries):
        self.data = entries

    def __iter__(self):
        return iter(self.data)

    def __contains__(self, key):
        return key in self.data

    def values(self):
        return self.data.values()

    def get(self, key, default=None):
        return self.data.get(key, default)


@pytest.mark.asyncio
async def test_options_update_listener(hass, extended_config_entry, monkeypatch):
    """Test options_update_listener: unloads platforms, forwards entry setups and refreshes the coordinator."""
    fake_coordinator = AsyncMock()
    fake_coordinator.async_refresh = AsyncMock()
    hass.data.setdefault(DOMAIN, {})[extended_config_entry.entry_id] = {
        DATA_COORDINATOR: fake_coordinator,
        "unsub_options_update_listener": lambda: None,
    }

    extended_config_entry.state = ConfigEntryState.LOADED
    extended_config_entry.setup_lock = asyncio.Lock()

    hass.config_entries._entries = FakeEntries({extended_config_entry.entry_id: extended_config_entry})

    monkeypatch.setattr(event, "async_track_time_interval", lambda hass, action, interval: lambda: None)

    unloaded = False

    async def dummy_unload(*args, **kwargs):
        nonlocal unloaded
        unloaded = True
        return True

    monkeypatch.setattr(hass.config_entries, "async_unload_platforms", dummy_unload)

    forward_called = False

    async def dummy_forward(*args, **kwargs):
        nonlocal forward_called
        forward_called = True
        return True

    monkeypatch.setattr(hass.config_entries, "async_forward_entry_setups", dummy_forward)

    async def dummy_reload(entry_id):
        await fake_coordinator.async_refresh()
        await hass.config_entries.async_unload_platforms(extended_config_entry, [])
        await hass.config_entries.async_forward_entry_setups(extended_config_entry, [])
        return True

    monkeypatch.setattr(hass.config_entries, "async_reload", dummy_reload)

    await options_update_listener(hass, extended_config_entry)
    assert unloaded is True
    assert forward_called is True
    fake_coordinator.async_refresh.assert_called_once()
