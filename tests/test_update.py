"""Tests for Solvis Update Entity.

Version: v3.0.0-beta # x-release-please-version
"""

from unittest.mock import MagicMock, patch

import pytest

from custom_components.solvis_control.const import (
    DOMAIN,
    LATEST_SW_VERSION_SC2,
    LATEST_SW_VERSION_SC3,
)
from custom_components.solvis_control.update import SolvisUpdateEntity
from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntry
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo


@pytest.fixture
def mock_solvis_update_entity_firmware(mock_coordinator, mock_device_info):
    """Fixture for a firmware update entity."""
    mock_coordinator.supported_version = 1
    entity = SolvisUpdateEntity(
        coordinator=mock_coordinator,
        device_info=mock_device_info,
        host="test_host",
        name="version_sc",
        modbus_address=32770,  # Corresponds to VERSIONSC
    )
    entity.coordinator.config_entry = MagicMock(entry_id="test_entry")
    entity.hass = MagicMock()
    return entity


@pytest.fixture
def mock_solvis_update_entity_firmware_sc2(mock_coordinator, mock_device_info):
    """Fixture for an SC2 firmware update entity."""
    mock_coordinator.supported_version = 2
    entity = SolvisUpdateEntity(
        coordinator=mock_coordinator,
        device_info=mock_device_info,
        host="test_host",
        name="version_sc",
        modbus_address=32770,  # Corresponds to VERSIONSC
    )
    entity.coordinator.config_entry = MagicMock(entry_id="test_entry")
    entity.hass = MagicMock()
    return entity


@pytest.fixture
def mock_solvis_update_entity_hardware(mock_coordinator, mock_device_info):
    """Fixture for a hardware update entity."""
    entity = SolvisUpdateEntity(
        coordinator=mock_coordinator,
        device_info=mock_device_info,
        host="test_host",
        name="version_nbg",
        modbus_address=32771,  # Corresponds to VERSIONNBG
    )
    entity.coordinator.config_entry = MagicMock(entry_id="test_entry")
    entity.hass = MagicMock()
    return entity


def test_firmware_update_initialization(mock_solvis_update_entity_firmware):
    """Test initialization of the firmware update entity."""
    entity = mock_solvis_update_entity_firmware
    assert entity.title == "Controller Firmware"
    assert entity.unique_id == "32770_1_version_sc"


def test_hardware_update_initialization(mock_solvis_update_entity_hardware):
    """Test initialization of the hardware update entity."""
    entity = mock_solvis_update_entity_hardware
    assert entity.title == "Network Board Firmware"
    assert entity.unique_id == "32771_1_version_nbg"


@pytest.mark.parametrize("fixture_name", ["mock_solvis_update_entity_firmware", "mock_solvis_update_entity_hardware"])
def test_update_device_info_uses_attributes(request, monkeypatch, fixture_name):
    entity = request.getfixturevalue(fixture_name)

    def reject_mapping_access(self, key):
        raise AssertionError("DeviceInfo mapping access is deprecated")

    monkeypatch.setattr(DeviceInfo, "__getitem__", reject_mapping_access)
    with patch("custom_components.solvis_control.update.dr.async_get") as mock_async_get:
        entity._update_value(12345, {})

    mock_async_get.return_value.async_get_device_by_identifier.assert_called_once_with(
        ("solvis", "test_address"),
        "test_entry",
    )


@pytest.mark.asyncio
async def test_firmware_update_version_processing(mock_solvis_update_entity_firmware):
    """Test the firmware update entity's version processing."""
    entity = mock_solvis_update_entity_firmware
    test_value = 32016  # Represents "3.20.16"

    with (
        patch("custom_components.solvis_control.entity.process_coordinator_data", return_value=(True, test_value, {})) as proc_patch,
        patch("custom_components.solvis_control.update.dr.async_get") as mock_async_get,
    ):

        mock_device_registry = MagicMock()
        mock_device = MagicMock()
        mock_device.id = "test_device_id"
        mock_async_get.return_value = mock_device_registry
        mock_device_registry.async_get_device_by_identifier.return_value = mock_device

        entity._handle_coordinator_update()

        proc_patch.assert_called_with(entity.coordinator.data, "version_sc")
        assert entity.installed_version == "3.20.16"
        assert entity.latest_version == LATEST_SW_VERSION_SC3
        mock_device_registry.async_update_device.assert_called_once_with(mock_device.id, sw_version="3.20.16")


@pytest.mark.asyncio
async def test_sc2_firmware_update_uses_sc2_latest_version(mock_solvis_update_entity_firmware_sc2):
    """Test SC2 firmware update entity uses the SC2 latest version."""
    entity = mock_solvis_update_entity_firmware_sc2
    test_value = 20506  # Represents "2.05.06"

    with (
        patch("custom_components.solvis_control.entity.process_coordinator_data", return_value=(True, test_value, {})) as proc_patch,
        patch("custom_components.solvis_control.update.dr.async_get") as mock_async_get,
    ):
        mock_device_registry = MagicMock()
        mock_device = MagicMock()
        mock_device.id = "test_device_id"
        mock_async_get.return_value = mock_device_registry
        mock_device_registry.async_get_device_by_identifier.return_value = mock_device

        entity._handle_coordinator_update()

        proc_patch.assert_called_with(entity.coordinator.data, "version_sc")
        assert entity.installed_version == "2.05.06"
        assert entity.latest_version == LATEST_SW_VERSION_SC2
        mock_device_registry.async_update_device.assert_called_once_with(mock_device.id, sw_version="2.05.06")


@pytest.mark.asyncio
async def test_hardware_update_version_processing(mock_solvis_update_entity_hardware):
    """Test the hardware update entity's version processing."""
    entity = mock_solvis_update_entity_hardware
    test_value = 10203  # Represents "1.02.03"

    with (
        patch("custom_components.solvis_control.entity.process_coordinator_data", return_value=(True, test_value, {})) as proc_patch,
        patch("custom_components.solvis_control.update.dr.async_get") as mock_async_get,
    ):

        mock_device_registry = MagicMock()
        mock_device = MagicMock()
        mock_device.id = "test_device_id"
        mock_async_get.return_value = mock_device_registry
        mock_device_registry.async_get_device_by_identifier.return_value = mock_device

        entity._handle_coordinator_update()

        proc_patch.assert_called_with(entity.coordinator.data, "version_nbg")
        assert entity.installed_version == "1.02.03"
        assert entity.latest_version == "1.02.03"  # Hardware version is its own latest
        mock_device_registry.async_update_device.assert_called_once_with(mock_device.id, hw_version="1.02.03")


@pytest.mark.asyncio
async def test_invalid_version_data(mock_solvis_update_entity_firmware):
    """Test that the entity handles invalid or incomplete version data."""
    entity = mock_solvis_update_entity_firmware

    # Test with None value
    with patch("custom_components.solvis_control.entity.process_coordinator_data", return_value=(True, None, {})):
        entity._handle_coordinator_update()
        assert entity.installed_version is None
        assert entity.latest_version is None

    # Test with short value
    with patch("custom_components.solvis_control.entity.process_coordinator_data", return_value=(True, 1234, {})):
        entity._handle_coordinator_update()
        assert entity.installed_version is None
        assert entity.latest_version is None


@pytest.mark.asyncio
async def test_update_value_only_updates_device_owned_by_config_entry(mock_solvis_update_entity_firmware, hass):
    """Devices with the same identifier in different entries are updated independently."""
    entity = mock_solvis_update_entity_firmware
    entity.hass = hass
    for entry_id in ("test_entry", "other_entry"):
        await hass.config_entries.async_add(
            ConfigEntry(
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
        )

    registry = dr.async_get(hass)
    identifier = next(iter(entity.device_info.identifiers))
    current_device = registry.async_get_or_create(
        config_entry_id="test_entry",
        identifiers={identifier},
        sw_version="0.00.00",
    )
    other_device = registry.async_get_or_create(
        config_entry_id="other_entry",
        identifiers={identifier},
        sw_version="9.99.99",
    )
    current_device_id = current_device.id
    other_device_id = other_device.id

    entity._update_value(12345, extra_attrs={})

    current_device = registry.async_get_device_by_identifier(identifier, "test_entry")
    other_device = registry.async_get_device_by_identifier(identifier, "other_entry")
    assert current_device is not None
    assert other_device is not None
    assert current_device.id == current_device_id
    assert current_device.sw_version == "1.23.45"
    assert other_device.id == other_device_id
    assert other_device.sw_version == "9.99.99"


@pytest.mark.asyncio
async def test_update_value_device_not_present(mock_solvis_update_entity_firmware, hass):
    """Version state is processed when no matching device is registered."""
    entity = mock_solvis_update_entity_firmware
    entity.hass = hass

    entity._update_value(12345, extra_attrs={})

    registry = dr.async_get(hass)
    assert registry.async_get_device_by_identifier(
        next(iter(entity.device_info.identifiers)),
        "test_entry",
    ) is None
    assert entity.installed_version == "1.23.45"
    assert entity.latest_version is None


def test_reset_value(mock_solvis_update_entity_firmware):
    """Test that _reset_value resets installed and latest version."""
    entity = mock_solvis_update_entity_firmware

    entity._attr_installed_version = "9.99.99"
    entity._attr_latest_version = "9.99.99"

    entity._reset_value()

    assert entity.installed_version is None
    assert entity.latest_version is None
