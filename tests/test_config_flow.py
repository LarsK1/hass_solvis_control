"""Tests for Solvis Control Config Flow.

Version: v2.1.0 # x-release-please-version
"""

import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from modbus_connection import ModbusConnectionError, ModbusError
import pytest
import voluptuous as vol

from custom_components.solvis_control.config_flow import (
    SolvisConfigFlow,
    SolvisOptionsFlow,
    get_solvis_devices,
    get_solvis_devices_options,
    get_solvis_hkr_names,
    get_solvis_modules,
    get_solvis_roomtempsensors,
    get_storage_type_options,
    get_storage_type_schema,
    validate_system_products,
    vol as config_flow_vol,
)
from custom_components.solvis_control.const import (
    CONF_BURNER_POWER_THERMAL_MAX,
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
    CONF_PORT,
    CONF_SYSTEM_PRODUCTS,
    CONF_UNKNOWN_SENSORS,
    DATA_COORDINATOR,
    DEVICE_VERSION,
    DOMAIN,
    MAC,
    POLL_RATE_DEFAULT,
    POLL_RATE_HIGH,
    POLL_RATE_SLOW,
    SOLVIS_PRODUCT_STORAGE_FAMILIES,
    SOLVIS_SYSTEM_PRODUCTS,
    STORAGE_TYPE_CONFIG,
    SolvisDeviceVersion,
)
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.data_entry_flow import AbortFlow, FlowResultType

_LOGGER = logging.getLogger("tests.test_config_flow")


async def create_test_config_entry(hass) -> ConfigEntry:
    """Create and add a test ConfigEntry."""
    config_data = {
        CONF_NAME: "Solvis",
        CONF_HOST: "10.0.0.131",
        CONF_PORT: 502,
        MAC: "40:33:be:13:b5:98",
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
        CONF_SYSTEM_PRODUCTS: [],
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
        CONF_UNKNOWN_SENSORS: False,
        "VERSIONSC": "1.23.45",
        "VERSIONNBG": "5.67.89",
        CONF_OPTION_13: list(STORAGE_TYPE_CONFIG.keys())[0],
        CONF_HKR1_NAME: None,
        CONF_HKR2_NAME: None,
        CONF_HKR3_NAME: None,
    }

    config_entry = ConfigEntry(
        version=3,
        minor_version=0,
        domain=DOMAIN,
        title="Solvis",
        data=config_data,
        source="user",
        entry_id="test_entry_id",
        unique_id="00:11:22:33:44:55",
        options={},
        discovery_keys={},
        subentries_data={},
    )

    await hass.config_entries.async_add(config_entry)
    await hass.async_block_till_done()

    return config_entry


def test_config_flow_and_options_flow_versions():
    """Test config and options flows use the current 3.0 schema version."""
    assert (SolvisConfigFlow.VERSION, SolvisConfigFlow.MINOR_VERSION) == (3, 0)
    assert (SolvisOptionsFlow.VERSION, SolvisOptionsFlow.MINOR_VERSION) == (3, 0)


@pytest.mark.asyncio
async def test_debug_modbus_patch(mock_modbus):
    assert mock_modbus is not None
    assert hasattr(mock_modbus, "read_input_registers")


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [26789]}], indirect=True)
async def test_config_flow_full(hass, mock_get_mac, mock_modbus) -> None:
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"

    # user input step user
    user_input = {
        CONF_NAME: "Solvis Heizung Test",
        CONF_HOST: "10.0.0.131",
        CONF_PORT: 502,
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "device"

    # user input step device
    device_input = {
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        CONF_SYSTEM_PRODUCTS: ["solvis_leo", "solvis_tim"],
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], device_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "features"

    # user input step features
    feature_input = {
        CONF_OPTION_1: True,
        CONF_OPTION_2: True,
        CONF_OPTION_3: False,
        CONF_OPTION_4: True,
        CONF_OPTION_5: False,
        CONF_OPTION_8: True,
        CONF_UNKNOWN_SENSORS: False,
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], feature_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "roomtempsensors"

    # user input step roomtempsensors
    roomtemp_input = {
        "hkr1_room_temp_sensor": "1",
        "hkr2_room_temp_sensor": "1",
        "hkr3_room_temp_sensor": "1",
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], roomtemp_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "storage_type"

    # user input step storage_type
    storage_input = {CONF_OPTION_13: list(STORAGE_TYPE_CONFIG.keys())[0]}

    result = await hass.config_entries.flow.async_configure(result["flow_id"], storage_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "hkr_names"

    # user input step hkr_names
    hkr_names_input = {
        CONF_HKR1_NAME: "hakaerr1",
        CONF_HKR2_NAME: "hakaerr2",
        CONF_HKR3_NAME: "hakaerr3",
    }

    result = await hass.config_entries.flow.async_configure(result["flow_id"], hkr_names_input)

    # check last step
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["title"] == "Solvis Heizung Test"

    # final check
    expected_data = {
        **user_input,
        **device_input,
        **feature_input,
        **storage_input,
        **hkr_names_input,
        "mac": "00:11:22:33:44:55",
        "VERSIONSC": "1.23.45",
        "VERSIONNBG": "2.67.89",
        CONF_OPTION_6: True,
        CONF_OPTION_7: False,
        CONF_OPTION_9: True,
        CONF_OPTION_10: False,
        CONF_OPTION_11: True,
        CONF_OPTION_12: False,
    }
    assert result["data"] == expected_data


def test_unknown_sensor_option_defaults_off_and_preserves_choice():
    assert get_solvis_modules({})({})[CONF_UNKNOWN_SENSORS] is False
    assert get_solvis_modules({CONF_UNKNOWN_SENSORS: True})({})[CONF_UNKNOWN_SENSORS] is True
    assert CONF_UNKNOWN_SENSORS not in get_solvis_modules({DEVICE_VERSION: "2"})({})


def test_unknown_sensor_option_handles_invalid_device_version():
    assert CONF_UNKNOWN_SENSORS not in get_solvis_modules({DEVICE_VERSION: "invalid"})({})


@pytest.mark.asyncio
async def test_system_product_defaults_enable_related_components():
    flow = SolvisConfigFlow()
    flow.async_step_features = AsyncMock(return_value="features")
    data = {
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        CONF_SYSTEM_PRODUCTS: ["solvis_max", "solvis_lea_pro", "solvis_tim_6kw", "solvis_solar_thermal"],
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }

    result = await flow.async_step_device(data)

    assert result == "features"
    assert flow.data[CONF_OPTION_4] is True
    assert flow.data[CONF_OPTION_8] is True
    assert flow.data[CONF_OPTION_3] is True


@pytest.mark.asyncio
async def test_system_product_defaults_accept_single_product_string():
    flow = SolvisConfigFlow()
    flow.async_step_features = AsyncMock(return_value="features")

    result = await flow.async_step_device(
        {
            DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
            CONF_SYSTEM_PRODUCTS: "solvis_tim_6kw",
            POLL_RATE_HIGH: 10,
            POLL_RATE_DEFAULT: 30,
            POLL_RATE_SLOW: 300,
        }
    )

    assert result == "features"
    assert flow.data[CONF_OPTION_8] is True


@pytest.mark.asyncio
async def test_solvis_mia_selection_enables_heatpump_component():
    flow = SolvisConfigFlow()
    flow.async_step_features = AsyncMock(return_value="features")

    result = await flow.async_step_device(
        {
            DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
            CONF_SYSTEM_PRODUCTS: ["solvis_mia"],
            POLL_RATE_HIGH: 10,
            POLL_RATE_DEFAULT: 30,
            POLL_RATE_SLOW: 300,
        }
    )

    assert result == "features"
    assert flow.data[CONF_OPTION_4] is True


@pytest.mark.asyncio
async def test_options_flow_preserves_explicitly_disabled_product_component():
    config_entry = Mock(
        entry_id="test_entry_id",
        data={CONF_SYSTEM_PRODUCTS: ["solvis_tom"], CONF_OPTION_8: False},
        options={},
    )
    flow = SolvisOptionsFlow(config_entry)
    flow.async_step_features = AsyncMock(return_value="features")

    result = await flow.async_step_device(
        {
            DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
            CONF_SYSTEM_PRODUCTS: ["solvis_tom"],
            POLL_RATE_HIGH: 10,
            POLL_RATE_DEFAULT: 30,
            POLL_RATE_SLOW: 300,
        }
    )

    assert result == "features"
    assert flow.data[CONF_OPTION_8] is False


def test_system_products_require_sc3():
    with pytest.raises(config_flow_vol.Invalid):
        validate_system_products(
            {
                DEVICE_VERSION: str(SolvisDeviceVersion.SC2),
                CONF_SYSTEM_PRODUCTS: ["solvis_leo"],
            }
        )


def test_system_product_choices_include_all_supported_products():
    assert set(SOLVIS_PRODUCT_STORAGE_FAMILIES) == set(SOLVIS_SYSTEM_PRODUCTS)
    assert set(SOLVIS_SYSTEM_PRODUCTS.values()) == {
        "SolvisBen",
        "SolvisLeo",
        "SolvisLea Pro",
        "SolvisLino",
        "SolvisBruno",
        "SolvisMia",
        "SolvisMax",
        "SolvisPia",
        "SolvisTim 3 kW",
        "SolvisTim 6 kW",
        "SolvisTom",
        "Gas-Brennwert",
        "Öl-Brennwert",
        "Fernwärme",
        "Solarthermie",
        "Kaminofen / Pelletkessel",
        "Frischwassersystem",
    }


@pytest.mark.parametrize(
    ("products", "expected_families"),
    [
        (["solvis_ben"], ("SolvisBen",)),
        (["solvis_max"], ("SolvisMax",)),
        (["solvis_lino"], ("SolvisBen", "SolvisMax")),
        (["solvis_bruno"], ("SolvisBen", "SolvisMax")),
        (["solvis_mia"], ("SolvisBen", "SolvisMax")),
        (["solvis_leo"], ("SolvisLeo",)),
        (["solvis_lea_pro"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
        (["solvis_pia"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
        (["solvis_gas_burner"], ("SolvisBen", "SolvisMax")),
        (["solvis_oil_burner"], ("SolvisBen", "SolvisMax")),
        (["solvis_district_heating"], ("SolvisMax",)),
        (["solvis_solar_thermal"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
        (["solvis_tim"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
        (["solvis_tim_6kw"], ("SolvisMax",)),
        (["solvis_tom"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
        (["solvis_fireplace_pellet"], ("SolvisBen", "SolvisMax")),
        (["solvis_fresh_water"], ("SolvisLeo", "SolvisBen", "SolvisMax")),
    ],
)
def test_storage_type_options_follow_product_compatibility(products, expected_families):
    storage_types = get_storage_type_options(products)
    actual_families = {
        family
        for family in ("SolvisLeo", "SolvisBen", "SolvisMax")
        if any(storage_type.startswith(family) for storage_type in storage_types)
    }

    assert storage_types
    assert actual_families == set(expected_families)


def test_storage_type_options_accept_single_product_string():
    assert get_storage_type_options("solvis_tim_6kw") == [
        storage_type
        for storage_type in STORAGE_TYPE_CONFIG
        if storage_type.startswith("SolvisMax")
    ]


def test_storage_type_options_keep_all_families_for_unmapped_products():
    assert get_storage_type_options(["unknown_product"]) == list(STORAGE_TYPE_CONFIG)


def test_storage_type_options_use_intersection_for_selected_components():
    assert get_storage_type_options(["solvis_max", "solvis_tim_6kw", "solvis_district_heating"]) == [
        storage_type
        for storage_type in STORAGE_TYPE_CONFIG
        if storage_type.startswith("SolvisMax")
    ]


def test_incompatible_product_combination_is_rejected():
    with pytest.raises(config_flow_vol.Invalid, match="solvis_products_incompatible"):
        validate_system_products(
            {
                DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
                CONF_SYSTEM_PRODUCTS: ["solvis_leo", "solvis_tim_6kw"],
            }
        )


def test_storage_type_schema_drops_incompatible_existing_selection():
    schema = get_storage_type_schema(
        {CONF_SYSTEM_PRODUCTS: ["solvis_district_heating"], CONF_OPTION_13: "SolvisBen Solo"}
    )

    assert schema({})[CONF_OPTION_13] == "SolvisMax 457 Solo/WP"
    assert schema({CONF_OPTION_13: "SolvisMax 457 Solo/WP"})[CONF_OPTION_13] == "SolvisMax 457 Solo/WP"
    with pytest.raises(config_flow_vol.Invalid):
        schema({CONF_OPTION_13: "SolvisBen Solo"})


def test_storage_type_schema_falls_back_when_products_have_no_common_storage():
    schema = get_storage_type_schema(
        {CONF_SYSTEM_PRODUCTS: ["solvis_leo", "solvis_tim_6kw"]}
    )

    assert schema({})[CONF_OPTION_13] == next(iter(STORAGE_TYPE_CONFIG))


def test_solvis_leo_storage_profile_uses_documented_volumes():
    assert STORAGE_TYPE_CONFIG["SolvisLeo 180"]["volumes"] == [100, 80, 0]


@pytest.mark.parametrize("schema_factory", [get_solvis_devices, get_solvis_devices_options])
@pytest.mark.parametrize(
    ("configured_products", "expected_products"),
    [({}, []), ({CONF_SYSTEM_PRODUCTS: ["solvis_tom"]}, ["solvis_tom"])],
)
def test_system_product_schemas_default_and_keep_selection(
    schema_factory, configured_products, expected_products
):
    validated = schema_factory(configured_products)({})

    assert validated[CONF_SYSTEM_PRODUCTS] == expected_products


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": None}], indirect=True)
async def test_config_flow_step_user_no_mac_address(hass, mock_get_mac, mock_modbus):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis Fehlerfall", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert "base" in result["errors"]
    assert result["errors"]["base"] == "mac_error"
    assert "device" in result["errors"]
    assert result["errors"]["device"] == "Could not find mac-address of device. Please enter the mac-address below manually."


@pytest.mark.asyncio
async def test_config_flow_step_user_input_mac_address(hass, mock_get_mac, mock_modbus):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis Fehlerfall", CONF_HOST: "10.0.0.131", CONF_PORT: 502, MAC: "00:11:22:33:44:55"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "device"


@pytest.mark.asyncio
@pytest.mark.parametrize("manual_mac", ["", "00:11:22:33:44:55"])
@pytest.mark.parametrize("reason", ["already_configured", "already_in_progress"])
async def test_config_flow_preserves_unique_id_abort(monkeypatch, manual_mac, reason):
    flow = SolvisConfigFlow()
    monkeypatch.setattr("custom_components.solvis_control.config_flow.get_mac", lambda host: "00:11:22:33:44:55")
    monkeypatch.setattr(flow, "async_set_unique_id", AsyncMock())
    fetch = AsyncMock()
    monkeypatch.setattr("custom_components.solvis_control.config_flow.fetch_modbus_value", fetch)

    if reason == "already_in_progress":
        flow.async_set_unique_id.side_effect = AbortFlow(reason)
    else:
        monkeypatch.setattr(flow, "_abort_if_unique_id_configured", Mock(side_effect=AbortFlow(reason)))

    with pytest.raises(AbortFlow) as exc:
        await flow.async_step_user({CONF_NAME: "Solvis", CONF_HOST: "10.0.0.131", CONF_PORT: 502, MAC: manual_mac})

    assert exc.value.reason == reason
    fetch.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [23456]}], indirect=True)
async def test_config_flow_allows_different_device_macs(hass, mock_modbus):
    """Different Solvis MAC addresses can be configured as separate entries."""
    config_flow = hass.config_entries.flow
    first_flow = await config_flow.async_init(DOMAIN, context={"source": "user"})
    first_result = await config_flow.async_configure(
        first_flow["flow_id"],
        {
            CONF_NAME: "Solvis One",
            CONF_HOST: "192.0.2.1",
            CONF_PORT: 502,
            MAC: "00:11:22:33:44:55",
        },
    )
    second_flow = await config_flow.async_init(DOMAIN, context={"source": "user"})
    second_result = await config_flow.async_configure(
        second_flow["flow_id"],
        {
            CONF_NAME: "Solvis Two",
            CONF_HOST: "192.0.2.2",
            CONF_PORT: 502,
            MAC: "00:11:22:33:44:66",
        },
    )

    assert first_result["type"] == FlowResultType.FORM
    assert first_result["step_id"] == "device"
    assert second_result["type"] == FlowResultType.FORM
    assert second_result["step_id"] == "device"


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [56789]}], indirect=True)
async def test_async_step_user_unexpected_exception(hass, mock_get_mac, mock_modbus, caplog):
    mock_get_mac.side_effect = RuntimeError("Unbekannter Fehler")

    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"
    assert "errors" in result
    assert result["errors"]["base"] == "unknown"
    assert "Unexpected error in config flow" in caplog.text


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"fail_read": True}], indirect=True)
async def test_config_flow_step_user_modbus_exception(hass, mock_modbus, mock_get_mac):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis Fehlerfall", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"
    assert "base" in result["errors"]
    assert result["errors"]["base"] == "modbus_error"
    assert "device" in result["errors"]
    assert "Read failed" in result["errors"]["device"]


@pytest.mark.asyncio
async def test_config_flow_step_user_connectionexception(monkeypatch, hass, mock_get_mac):
    async def fake_fetch(*args, **kwargs):
        raise ModbusConnectionError("Test connection error")

    monkeypatch.setattr(
        "custom_components.solvis_control.config_flow.fetch_modbus_value",
        fake_fetch,
    )

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    user_input = {CONF_NAME: "X", CONF_HOST: "1.2.3.4", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"]["base"] == "cannot_connect"
    assert result["errors"]["device"] == "Test connection error"


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [56789]}], indirect=True)
async def test_config_flow_step_device_invalid_poll_rate_high(hass, mock_modbus, mock_get_mac):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # user input step device - invalid poll rate high / default
    device_input = {DEVICE_VERSION: str(SolvisDeviceVersion.SC3), POLL_RATE_HIGH: 15, POLL_RATE_DEFAULT: 10, POLL_RATE_SLOW: 30}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], device_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert "base" in result.get("errors", {})
    assert "poll_rate_invalid_high" in result.get("errors", {}).get("base", "")


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [56789]}], indirect=True)
async def test_config_flow_step_device_invalid_poll_rate_slow(hass, mock_modbus, mock_get_mac):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    # user input step user
    user_input = {CONF_NAME: "Solvis", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input)

    # user input step device - invalid poll rate slow / default
    device_input = {DEVICE_VERSION: str(SolvisDeviceVersion.SC3), POLL_RATE_HIGH: 5, POLL_RATE_DEFAULT: 10, POLL_RATE_SLOW: 12}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], device_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert "base" in result.get("errors", {})
    assert "poll_rate_invalid_slow" in result.get("errors", {}).get("base", "")


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize(
    ("mock_modbus", "expected_options"),
    [
        ({"32770": [12345], "32771": [56789], 2: [1]}, {CONF_OPTION_1: False, CONF_OPTION_2: False}),
        ({"32770": [12345], "32771": [56789], 2: [2]}, {CONF_OPTION_1: True, CONF_OPTION_2: False}),
        ({"32770": [12345], "32771": [56789], 2: [3]}, {CONF_OPTION_1: True, CONF_OPTION_2: True}),
    ],
    indirect=["mock_modbus"],
)
async def test_config_flow_step_features_hkr_presets(hass, mock_modbus, mock_get_mac, expected_options):
    # start config flow
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})

    assert "flow_id" in result
    flow_id = result["flow_id"]

    # user input step user
    user_input = {CONF_NAME: "Solvis", CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.flow.async_configure(flow_id, user_input)

    # user input step device
    device_input = {DEVICE_VERSION: str(SolvisDeviceVersion.SC3), POLL_RATE_HIGH: 10, POLL_RATE_DEFAULT: 30, POLL_RATE_SLOW: 300}
    result = await hass.config_entries.flow.async_configure(flow_id, device_input)

    assert "type" in result
    assert result["type"] == FlowResultType.FORM

    # check
    validated_data = result["data_schema"]({})
    for key, expected_value in expected_options.items():
        actual_value = validated_data.get(key, None)
        assert actual_value == expected_value


@pytest.mark.asyncio
async def test_config_flow_step_features_exception(monkeypatch, hass, mock_get_mac, caplog):
    async def fake_fetch(*args, **kwargs):
        raise Exception("Err")

    monkeypatch.setattr(
        "custom_components.solvis_control.config_flow.fetch_modbus_value",
        fake_fetch,
    )
    caplog.set_level(logging.WARNING)

    flow = SolvisConfigFlow()
    flow.hass = hass
    await flow.async_step_user({CONF_NAME: "X", CONF_HOST: "h", CONF_PORT: 502})
    await flow.async_step_device(
        {
            DEVICE_VERSION: "1",
            POLL_RATE_HIGH: 5,
            POLL_RATE_DEFAULT: 10,
            POLL_RATE_SLOW: 30,
        }
    )
    result = await flow.async_step_features(None)

    assert result["step_id"] == "features"
    vals = result["data_schema"]({})
    assert vals[CONF_OPTION_1] is False
    assert vals[CONF_OPTION_2] is False
    assert "Got no value for register 2: setting default 1." in caplog.text


@pytest.mark.asyncio
async def test_get_solvis_devices_options_defaults():
    schema = get_solvis_devices_options({})
    validated_data = schema({})

    assert validated_data[DEVICE_VERSION] == str(SolvisDeviceVersion.SC3)
    assert validated_data[POLL_RATE_HIGH] == 10
    assert validated_data[POLL_RATE_DEFAULT] == 30
    assert validated_data[POLL_RATE_SLOW] == 300


def test_get_storage_type_schema_keeps_existing_burner_power():
    storage_type = next(iter(STORAGE_TYPE_CONFIG))
    schema = get_storage_type_schema(
        {CONF_OPTION_13: storage_type, CONF_BURNER_POWER_THERMAL_MAX: 18.5}
    )

    assert schema({})[CONF_BURNER_POWER_THERMAL_MAX] == 18.5


@pytest.mark.asyncio
async def test_fetch_versions_requires_existing_coordinator(hass):
    flow = SolvisOptionsFlow(
        Mock(entry_id="entry", data={CONF_HOST: "host", CONF_PORT: 502}, options={})
    )
    flow.hass = hass
    hass.data = {}

    with pytest.raises(ModbusConnectionError, match="Missing coordinator"):
        await flow._fetch_versions_from_existing_connection()


@pytest.mark.asyncio
async def test_fetch_versions_requires_modbus_client(hass):
    flow = SolvisOptionsFlow(
        Mock(entry_id="entry", data={CONF_HOST: "host", CONF_PORT: 502}, options={})
    )
    flow.hass = hass
    hass.data = {DOMAIN: {"entry": {DATA_COORDINATOR: SimpleNamespace()}}}

    with pytest.raises(ModbusConnectionError, match="Missing Modbus client"):
        await flow._fetch_versions_from_existing_connection()


@pytest.mark.asyncio
async def test_fetch_versions_rejects_empty_response(hass):
    flow = SolvisOptionsFlow(
        Mock(entry_id="entry", data={CONF_HOST: "host", CONF_PORT: 502}, options={})
    )
    flow.hass = hass
    modbus = Mock(read_input_registers=AsyncMock(return_value=[]))
    hass.data = {DOMAIN: {"entry": {DATA_COORDINATOR: Mock(modbus=modbus)}}}

    with pytest.raises(ModbusError, match="Invalid response.*register 32770"):
        await flow._fetch_versions_from_existing_connection()


@pytest.mark.parametrize(
    ("input_data", "expected_output"),
    [
        ({}, {"hkr1_room_temp_sensor": "1"}),
        ({CONF_OPTION_1: True}, {"hkr1_room_temp_sensor": "1", "hkr2_room_temp_sensor": "1"}),
        ({CONF_OPTION_2: True}, {"hkr1_room_temp_sensor": "1", "hkr3_room_temp_sensor": "1"}),
        ({CONF_OPTION_1: True, CONF_OPTION_2: True}, {"hkr1_room_temp_sensor": "1", "hkr2_room_temp_sensor": "1", "hkr3_room_temp_sensor": "1"}),
    ],
)
def test_get_solvis_roomtempsensors(input_data, expected_output):
    schema = get_solvis_roomtempsensors(input_data)
    validated = schema({})
    assert validated == expected_output


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [56789]}], indirect=True)
@pytest.mark.parametrize(
    ("conf_option_1", "conf_option_2", "roomtemp_input", "expected_roomtemp_options"),
    [
        # Case 1: Only hkr1 is available (CONF_OPTION_1=False, CONF_OPTION_2=False)
        (
            False,
            False,
            {"hkr1_room_temp_sensor": "1"},
            {
                CONF_OPTION_6: True,  # hkr1 == "1"
                CONF_OPTION_7: False,  # hkr1 != "2"
                CONF_OPTION_9: False,  # hkr2 not provided -> False
                CONF_OPTION_10: False,  # hkr2 not provided -> False
                CONF_OPTION_11: False,  # hkr3 not provided -> False
                CONF_OPTION_12: False,  # hkr3 not provided -> False
            },
        ),
        # Case 2: hkr1 and hkr2 available (CONF_OPTION_1=True, CONF_OPTION_2=False)
        (
            True,
            False,
            {"hkr1_room_temp_sensor": "1", "hkr2_room_temp_sensor": "2"},
            {
                CONF_OPTION_6: True,  # hkr1 == "1"
                CONF_OPTION_7: False,  # hkr1 != "2"
                CONF_OPTION_9: False,  # hkr2 != "1"
                CONF_OPTION_10: True,  # hkr2 == "2"
                CONF_OPTION_11: False,  # hkr3 not provided -> False
                CONF_OPTION_12: False,  # hkr3 not provided -> False
            },
        ),
        # Case 3: hkr1, hkr2 und hkr3 verfügbar (CONF_OPTION_1=True, CONF_OPTION_2=True)
        (
            True,
            True,
            {"hkr1_room_temp_sensor": "2", "hkr2_room_temp_sensor": "1", "hkr3_room_temp_sensor": "2"},
            {
                CONF_OPTION_6: False,  # hkr1 != "1"
                CONF_OPTION_7: True,  # hkr1 == "2"
                CONF_OPTION_9: True,  # hkr2 == "1"
                CONF_OPTION_10: False,  # hkr2 != "2"
                CONF_OPTION_11: False,  # hkr3 != "1"
                CONF_OPTION_12: True,  # hkr3 == "2"
            },
        ),
    ],
)
@pytest.mark.parametrize("unknown_sensors", [False, True])
async def test_options_flow_full(hass, mock_get_mac, mock_modbus, conf_option_1, conf_option_2, roomtemp_input, expected_roomtemp_options, unknown_sensors) -> None:
    # Create test config entry
    config_entry = await create_test_config_entry(hass)

    # >>> start options flow <<<
    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "init"
    flow_id = result.get("flow_id")
    assert flow_id is not None

    # Step "init"
    user_input = {CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.options.async_configure(flow_id, user_input)
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "device"
    flow_id = result.get("flow_id")

    # Step "device"
    device_input = {
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        CONF_SYSTEM_PRODUCTS: ["solvis_tom"],
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }
    result = await hass.config_entries.options.async_configure(flow_id, device_input)
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "features"
    flow_id = result.get("flow_id")

    # Step "features"
    feature_input = {
        CONF_OPTION_1: conf_option_1,
        CONF_OPTION_2: conf_option_2,
        CONF_OPTION_3: False,
        CONF_OPTION_4: False,
        CONF_OPTION_5: False,
        CONF_OPTION_8: True,
        CONF_UNKNOWN_SENSORS: unknown_sensors,
    }
    result = await hass.config_entries.options.async_configure(flow_id, feature_input)
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "roomtempsensors"
    flow_id = result.get("flow_id")

    # Step "roomtempsensors"
    result = await hass.config_entries.options.async_configure(flow_id, roomtemp_input)

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "storage_type"

    # step storage_input
    storage_input = {CONF_OPTION_13: list(STORAGE_TYPE_CONFIG.keys())[0]}
    result = await hass.config_entries.options.async_configure(flow_id, storage_input)

    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["title"] == "Solvis"

    # Build expected data merging all inputs and expected room temperature options
    expected_data = {
        **user_input,
        **device_input,
        **feature_input,
        "mac": "40:33:be:13:b5:98",
        "VERSIONSC": "1.23.45",
        "VERSIONNBG": "5.67.89",
        CONF_NAME: "Solvis",
        **expected_roomtemp_options,
        CONF_OPTION_13: list(STORAGE_TYPE_CONFIG.keys())[0],
        CONF_HKR1_NAME: None,
        CONF_HKR2_NAME: None,
        CONF_HKR3_NAME: None,
    }
    assert result["data"] == expected_data


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"fail_read": True}], indirect=True)
async def test_options_flow_step_init_modbus_exception(hass, mock_get_mac, mock_modbus) -> None:
    config_entry = Mock(spec=ConfigEntry)
    config_entry.entry_id = "test_entry_id"
    config_entry.data = {
        CONF_NAME: "Solvis",
        CONF_HOST: "10.0.0.131",
        CONF_PORT: 502,
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }
    config_entry.options = {}
    flow = SolvisOptionsFlow(config_entry)
    flow.hass = Mock()
    flow.hass.data = {
        DOMAIN: {
            config_entry.entry_id: {
                DATA_COORDINATOR: Mock(modbus=mock_modbus),
            }
        }
    }
    mock_modbus.read_input_registers.side_effect = ModbusError("Read failed")
    result = await flow.async_step_init({CONF_HOST: "10.0.0.131", CONF_PORT: 502})

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "init"
    assert result["errors"]["base"] == "modbus_error"
    assert "Read failed" in result["errors"]["device"]


@pytest.mark.asyncio
async def test_options_flow_step_init_uses_existing_connection(monkeypatch, hass, mock_get_mac, mock_modbus):
    fake_fetch = AsyncMock(side_effect=ModbusConnectionError("Test connection error"))
    monkeypatch.setattr("custom_components.solvis_control.config_flow.fetch_modbus_value", fake_fetch)

    config_entry = Mock(spec=ConfigEntry)
    config_entry.entry_id = "test_entry_id"
    config_entry.data = {
        CONF_NAME: "Solvis",
        CONF_HOST: "10.0.0.131",
        CONF_PORT: 502,
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }
    config_entry.options = {}
    flow = SolvisOptionsFlow(config_entry)
    flow.hass = Mock()
    flow.hass.data = {
        DOMAIN: {
            config_entry.entry_id: {
                DATA_COORDINATOR: Mock(modbus=mock_modbus),
            }
        }
    }
    mock_modbus.read_input_registers = AsyncMock(side_effect=[[12345], [26789]])
    result = await flow.async_step_init({CONF_HOST: "10.0.0.131", CONF_PORT: 502})

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "device"
    fake_fetch.assert_not_called()

    # Changing the connection target should fall back to fetch_modbus_value and surface ConnectionException
    result = await flow.async_step_init({CONF_HOST: "1.2.3.4", CONF_PORT: 502})
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "init"
    assert result["errors"]["base"] == "cannot_connect"
    assert "Test connection error" in result["errors"]["device"]
    fake_fetch.assert_called_once()


@pytest.mark.asyncio
async def test_options_flow_step_init_generic_exception(hass, mock_get_mac, mock_modbus):
    async def fake_fetch(*args, **kwargs):
        raise ValueError("Test generic error")

    config_entry = Mock(spec=ConfigEntry)
    config_entry.entry_id = "test_entry_id"
    config_entry.data = {
        CONF_NAME: "Solvis",
        CONF_HOST: "10.0.0.131",
        CONF_PORT: 502,
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        POLL_RATE_HIGH: 10,
        POLL_RATE_DEFAULT: 30,
        POLL_RATE_SLOW: 300,
    }
    config_entry.options = {}
    flow = SolvisOptionsFlow(config_entry)
    flow.hass = Mock()
    flow.hass.data = {}
    with patch("custom_components.solvis_control.config_flow.fetch_modbus_value", side_effect=fake_fetch):
        result = await flow.async_step_init({CONF_HOST: "10.0.0.131", CONF_PORT: 502})

    # check
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "init"
    assert result["errors"]["base"] == "unknown"
    assert "Test generic error" in result["errors"]["device"]


@pytest.mark.asyncio
@pytest.mark.parametrize("mock_get_mac", [{"mac": "00:11:22:33:44:55"}], indirect=True)
@pytest.mark.parametrize("mock_modbus", [{"32770": [12345], "32771": [56789]}], indirect=True)
async def test_options_flow_step_device_invalid_poll_rate(hass, mock_get_mac, mock_modbus) -> None:
    config_entry = await create_test_config_entry(hass)

    # >>> start options flow <<<
    result = await hass.config_entries.options.async_init(config_entry.entry_id)

    flow_id = result.get("flow_id")

    # user input step init
    user_input = {CONF_HOST: "10.0.0.131", CONF_PORT: 502}
    result = await hass.config_entries.options.async_configure(flow_id, user_input)

    # user input step device - invalid poll rate high / default
    device_input = {
        DEVICE_VERSION: str(SolvisDeviceVersion.SC3),
        POLL_RATE_HIGH: 15,
        POLL_RATE_DEFAULT: 10,
        POLL_RATE_SLOW: 30,
    }
    result = await hass.config_entries.options.async_configure(flow_id, device_input)

    # check
    assert result["type"] == FlowResultType.FORM
    assert "base" in result.get("errors", {})
    assert "poll_rate_invalid_high" in result.get("errors", {}).get("base", "")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("user_input", "expected_options"),
    [
        (
            {"hkr1_room_temp_sensor": "1"},
            {CONF_OPTION_9: False, CONF_OPTION_10: False, CONF_OPTION_11: False, CONF_OPTION_12: False},
        ),
        (
            {"hkr1_room_temp_sensor": "1", "hkr2_room_temp_sensor": "2"},
            {CONF_OPTION_9: False, CONF_OPTION_10: True, CONF_OPTION_11: False, CONF_OPTION_12: False},
        ),
        (
            {"hkr1_room_temp_sensor": "1", "hkr3_room_temp_sensor": "1"},
            {CONF_OPTION_9: False, CONF_OPTION_10: False, CONF_OPTION_11: True, CONF_OPTION_12: False},
        ),
    ],
)
async def test_config_flow_step_roomtempsensors(user_input, expected_options):
    flow = SolvisConfigFlow()
    flow.data = {CONF_NAME: "TestDevice"}
    await flow.async_step_roomtempsensors(user_input)
    for option, expected in expected_options.items():
        assert flow.data.get(option) == expected


@pytest.mark.parametrize(
    ("data", "expected_keys"),
    [
        ({}, {CONF_HKR1_NAME}),
        ({CONF_OPTION_1: True}, {CONF_HKR1_NAME, CONF_HKR2_NAME}),
        ({CONF_OPTION_2: True}, {CONF_HKR1_NAME, CONF_HKR3_NAME}),
        ({CONF_OPTION_1: True, CONF_OPTION_2: True}, {CONF_HKR1_NAME, CONF_HKR2_NAME, CONF_HKR3_NAME}),
    ],
)
def test_get_solvis_hkr_names_schema(data, expected_keys):
    schema: vol.Schema = get_solvis_hkr_names(data)
    validated = schema({})
    assert set(validated.keys()) == expected_keys


@pytest.mark.asyncio
async def test_async_step_hkr_names_ignores_empty_values(hass):
    flow = SolvisConfigFlow()
    flow.hass = hass
    flow.data = {
        CONF_NAME: "TestDevice",
        CONF_OPTION_1: True,
        CONF_OPTION_2: True,
    }

    flow.async_create_entry = Mock(return_value={"type": "create_entry"})

    user_input = {
        CONF_HKR1_NAME: "",
        CONF_HKR2_NAME: None,
        CONF_HKR3_NAME: "Wohnzimmer",
    }

    await flow.async_step_hkr_names(user_input)

    assert CONF_HKR1_NAME not in flow.data
    assert CONF_HKR2_NAME not in flow.data
    assert flow.data[CONF_HKR3_NAME] == "Wohnzimmer"


@pytest.mark.asyncio
@pytest.mark.parametrize(("state", "expect_persist"), [(ConfigEntryState.SETUP_RETRY, True), (ConfigEntryState.LOADED, False)])
async def test_options_flow_storage_type_persists_data_when_not_loaded(state, expect_persist):
    """New options must be written to entry.data (and reloaded) when the update listener is not active."""
    config_entry = Mock(spec=ConfigEntry)
    config_entry.entry_id = "test_entry_id"
    config_entry.data = {CONF_NAME: "Solvis", CONF_HOST: "192.168.2.53", CONF_PORT: 502}
    config_entry.options = {}
    config_entry.state = state

    flow = SolvisOptionsFlow(config_entry)
    flow.hass = Mock()
    flow.hass.config_entries.async_get_entry.return_value = config_entry
    flow.data[CONF_HOST] = "192.168.1.54"
    flow.async_create_entry = Mock(return_value={"type": "create_entry"})

    await flow.async_step_storage_type({})

    if expect_persist:
        flow.hass.config_entries.async_update_entry.assert_called_once()
        assert flow.hass.config_entries.async_update_entry.call_args.kwargs["data"][CONF_HOST] == "192.168.1.54"
        flow.hass.config_entries.async_schedule_reload.assert_called_once_with("test_entry_id")
    else:
        flow.hass.config_entries.async_update_entry.assert_not_called()
        flow.hass.config_entries.async_schedule_reload.assert_not_called()
    flow.async_create_entry.assert_called_once()
