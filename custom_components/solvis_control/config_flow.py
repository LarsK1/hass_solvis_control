"""ConfigFlow for Solvis Control.

Version: v2.1.3 # x-release-please-version
"""

import logging

from modbus_connection import ModbusConnectionError, ModbusError, ModbusTimeoutError
import voluptuous as vol
from voluptuous.schema_builder import Schema

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import AbortFlow, FlowResult
from homeassistant.helpers import config_validation as cv, selector
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.typing import ConfigType

from .const import (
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
    STORAGE_TYPE_CONFIG,
    SolvisDeviceVersion,
    SOLVIS_SYSTEM_PRODUCTS,
)
from .utils.helpers import fetch_modbus_value, get_mac

_LOGGER = logging.getLogger(__name__)


SolvisVersionSelect = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            selector.SelectOptionDict(value=str(SolvisDeviceVersion.SC3), label="SolvisControl 3"),
            selector.SelectOptionDict(
                value=str(SolvisDeviceVersion.SC2),
                label="SolvisControl 2 mit SolvisRemote",
            ),
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
    )
)

SolvisSystemProductSelect = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            selector.SelectOptionDict(value=value, label=label)
            for value, label in SOLVIS_SYSTEM_PRODUCTS.items()
        ],
        multiple=True,
        mode=selector.SelectSelectorMode.LIST,
    )
)


SolvisRoomTempSelect = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            selector.SelectOptionDict(
                value="0",
                label="deaktiviert",
            ),
            selector.SelectOptionDict(
                value="1",
                label="lesen",
            ),
            selector.SelectOptionDict(
                value="2",
                label="schreiben",
            ),
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
    )
)


BurnerPowerThermalMaxSelector = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=0.1,
        step=0.1,
        unit_of_measurement="kW",
        mode=selector.NumberSelectorMode.BOX,
    )
)


def validate_poll_rates(data):
    if data[POLL_RATE_DEFAULT] % data[POLL_RATE_HIGH] != 0:
        raise vol.Invalid(cv.string("poll_rate_invalid_high"))
    if data[POLL_RATE_SLOW] % data[POLL_RATE_DEFAULT] != 0:
        raise vol.Invalid(cv.string("poll_rate_invalid_slow"))
    return data


def validate_system_products(data: ConfigType) -> None:
    """Ensure product labels are only used with the supported SC3 controller."""
    products = data.get(CONF_SYSTEM_PRODUCTS, [])
    if isinstance(products, str):
        products = [products]
    if products and data.get(DEVICE_VERSION) not in (1, "1", "SC3"):
        raise vol.Invalid(cv.string("solvis_products_require_sc3"))
    if get_compatible_storage_families(products) == set():
        raise vol.Invalid(cv.string("solvis_products_incompatible"))


def apply_system_product_defaults(data: ConfigType) -> None:
    """Preselect related component options for the selected Solvis products."""
    products = data.get(CONF_SYSTEM_PRODUCTS, [])
    if isinstance(products, str):
        products = [products]
    if any(product in products for product in ("solvis_leo", "solvis_lea_pro", "solvis_mia", "solvis_pia")):
        data[CONF_OPTION_4] = True
    if "solvis_solar_thermal" in products:
        data[CONF_OPTION_3] = True
    if any(product in products for product in ("solvis_tim", "solvis_tim_6kw", "solvis_tom")):
        data[CONF_OPTION_8] = True


def get_host_schema_config(data: ConfigType) -> Schema:
    return vol.Schema(
        {
            vol.Required(CONF_NAME, default="Solvis Heizung"): str,
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): str,
            vol.Required(CONF_PORT, default=502): int,
            vol.Optional(MAC, default=""): str,
        }
    )


def get_host_schema_options(data: ConfigType) -> Schema:
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=data.get(CONF_HOST)): str,
            vol.Required(CONF_PORT, default=data.get(CONF_PORT)): int,
        }
    )


def get_solvis_devices(data: ConfigType) -> Schema:
    return vol.Schema(
        {
            vol.Required(DEVICE_VERSION, default=str(SolvisDeviceVersion.SC3)): SolvisVersionSelect,
            vol.Optional(CONF_SYSTEM_PRODUCTS, default=data.get(CONF_SYSTEM_PRODUCTS, [])): SolvisSystemProductSelect,
            vol.Required(POLL_RATE_HIGH, default=10): vol.All(vol.Coerce(int), vol.Range(min=2)),
            vol.Required(POLL_RATE_DEFAULT, default=30): vol.All(vol.Coerce(int), vol.Range(min=2)),
            vol.Required(POLL_RATE_SLOW, default=300): vol.All(vol.Coerce(int), vol.Range(min=10)),
        },
        extra=vol.ALLOW_EXTRA,
    )


def get_solvis_devices_options(data: ConfigType) -> Schema:
    return vol.Schema(
        {
            vol.Required(DEVICE_VERSION, default=str(SolvisDeviceVersion.SC3)): SolvisVersionSelect,
            vol.Optional(CONF_SYSTEM_PRODUCTS, default=data.get(CONF_SYSTEM_PRODUCTS, [])): SolvisSystemProductSelect,
            vol.Required(POLL_RATE_HIGH, default=data.get(POLL_RATE_HIGH, 10)): vol.All(vol.Coerce(int), vol.Range(min=2)),
            vol.Required(POLL_RATE_DEFAULT, default=data.get(POLL_RATE_DEFAULT, 30)): vol.All(vol.Coerce(int), vol.Range(min=2)),
            vol.Required(POLL_RATE_SLOW, default=data.get(POLL_RATE_SLOW, 300)): vol.All(vol.Coerce(int), vol.Range(min=10)),
        },
        extra=vol.ALLOW_EXTRA,
    )


def get_solvis_modules(data: ConfigType) -> Schema:
    schema_fields = {
        vol.Required(CONF_OPTION_1, default=data.get(CONF_OPTION_1, False)): bool,  # HKR 2
        vol.Required(CONF_OPTION_2, default=data.get(CONF_OPTION_2, False)): bool,  # HKR 3
        vol.Required(CONF_OPTION_3, default=data.get(CONF_OPTION_3, False)): bool,  # solar collectors
        vol.Required(CONF_OPTION_4, default=data.get(CONF_OPTION_4, False)): bool,  # heat pump
        vol.Required(CONF_OPTION_8, default=data.get(CONF_OPTION_8, False)): bool,  # PV2Heat
        vol.Required(CONF_OPTION_5, default=data.get(CONF_OPTION_5, False)): bool,  # heat meter
    }
    try:
        device_version = int(data.get(DEVICE_VERSION, SolvisDeviceVersion.SC3))
    except (TypeError, ValueError):
        device_version = None
    if device_version == SolvisDeviceVersion.SC3:
        schema_fields[
            vol.Required(
                CONF_UNKNOWN_SENSORS,
                default=data.get(CONF_UNKNOWN_SENSORS, False),
            )
        ] = bool

    return vol.Schema(schema_fields)


def get_solvis_roomtempsensors(data: ConfigType) -> Schema:
    schema_fields = {
        vol.Required(
            "hkr1_room_temp_sensor",
            default="1",
        ): SolvisRoomTempSelect,
    }
    if data.get(CONF_OPTION_1, False):
        schema_fields[
            vol.Required(
                "hkr2_room_temp_sensor",
                default="1",
            )
        ] = SolvisRoomTempSelect
    if data.get(CONF_OPTION_2, False):
        schema_fields[
            vol.Required(
                "hkr3_room_temp_sensor",
                default="1",
            )
        ] = SolvisRoomTempSelect
    return vol.Schema(schema_fields)


def get_solvis_roomtempsensors_options(data: ConfigType) -> Schema:
    schema_fields = {
        vol.Required(
            "hkr1_room_temp_sensor",
            default="2" if data.get(CONF_OPTION_7) else ("1" if data.get(CONF_OPTION_6) else "0"),
        ): SolvisRoomTempSelect,
    }
    if data.get(CONF_OPTION_1, False):
        schema_fields[
            vol.Required(
                "hkr2_room_temp_sensor",
                default="2" if data.get(CONF_OPTION_10) else ("1" if data.get(CONF_OPTION_9) else "0"),
            )
        ] = SolvisRoomTempSelect
    if data.get(CONF_OPTION_2, False):
        schema_fields[
            vol.Required(
                "hkr3_room_temp_sensor",
                default="2" if data.get(CONF_OPTION_12) else ("1" if data.get(CONF_OPTION_11) else "0"),
            )
        ] = SolvisRoomTempSelect
    return vol.Schema(schema_fields)


def get_solvis_hkr_names(data: dict) -> vol.Schema:
    schema_fields: dict[vol.Optional, type] = {
        vol.Optional(CONF_HKR1_NAME, default=data.get(CONF_HKR1_NAME, "")): str,
    }

    if data.get(CONF_OPTION_1, False):
        schema_fields[vol.Optional(CONF_HKR2_NAME, default=data.get(CONF_HKR2_NAME, ""))] = str

    if data.get(CONF_OPTION_2, False):
        schema_fields[vol.Optional(CONF_HKR3_NAME, default=data.get(CONF_HKR3_NAME, ""))] = str

    return vol.Schema(schema_fields)


def get_compatible_storage_families(system_products: list[str] | str | None) -> set[str] | None:
    """Return storage families compatible with every selected product."""
    if isinstance(system_products, str):
        system_products = [system_products]

    compatible_families = None
    for product in system_products or []:
        product_families = SOLVIS_PRODUCT_STORAGE_FAMILIES.get(product)
        if product_families is None:
            continue
        if compatible_families is None:
            compatible_families = set(product_families)
        else:
            compatible_families.intersection_update(product_families)

    return compatible_families


def get_storage_type_options(system_products: list[str] | str | None) -> list[str]:
    """Return storage types compatible with all selected Solvis products."""
    storage_families = get_compatible_storage_families(system_products)
    if storage_families is None:
        return list(STORAGE_TYPE_CONFIG)

    return [
        storage_type
        for storage_type in STORAGE_TYPE_CONFIG
        if any(storage_type.startswith(family) for family in storage_families)
    ]


def get_storage_type_schema(data: ConfigType) -> Schema:
    storage_types = get_storage_type_options(data.get(CONF_SYSTEM_PRODUCTS))
    if not storage_types:
        storage_types = list(STORAGE_TYPE_CONFIG)
    selected_storage_type = data.get(CONF_OPTION_13)
    if selected_storage_type not in storage_types:
        selected_storage_type = storage_types[0]
    schema_fields = {
        vol.Required(CONF_OPTION_13, default=selected_storage_type): vol.In(storage_types),
    }

    burner_power_max = data.get(CONF_BURNER_POWER_THERMAL_MAX)
    if burner_power_max is None:
        schema_fields[vol.Optional(CONF_BURNER_POWER_THERMAL_MAX)] = BurnerPowerThermalMaxSelector
    else:
        schema_fields[vol.Optional(CONF_BURNER_POWER_THERMAL_MAX, default=burner_power_max)] = BurnerPowerThermalMaxSelector

    return vol.Schema(schema_fields)


class SolvisConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 3
    MINOR_VERSION = 0

    def __init__(self) -> None:
        """Init the ConfigFlow."""
        _LOGGER.info(f"Initialize config flow for {DOMAIN}")
        self.data: ConfigType = {}
        self.client = None

    async def async_step_user(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            self.data = user_input
            try:
                if self.data[MAC] == "":
                    _LOGGER.debug(f"calling get_mac for {user_input[CONF_HOST]}")
                    mac_address = get_mac(user_input[CONF_HOST])

                    if not mac_address:
                        errors["base"] = "mac_error"
                        errors["device"] = "Could not find mac-address of device. Please enter the mac-address below manually."
                        return self.async_show_form(
                            step_id="user",
                            data_schema=get_host_schema_config(self.data),
                            errors=errors,
                        )
                    self.data[MAC] = format_mac(mac_address)
                    await self.async_set_unique_id(format_mac(mac_address))
                    self._abort_if_unique_id_configured()
                else:
                    self.data[MAC] = format_mac(self.data[MAC])
                    await self.async_set_unique_id(self.data[MAC])
                    self._abort_if_unique_id_configured()

                versionsc_raw, versionnbg_raw = await fetch_modbus_value(self.hass, [32770, 32771], 1, user_input[CONF_HOST], user_input[CONF_PORT])

            except (ModbusConnectionError, ModbusTimeoutError) as exc:
                _LOGGER.error(f"ConnectionException: {exc}")
                errors["base"] = "cannot_connect"
                errors["device"] = str(exc)
                return self.async_show_form(
                    step_id="user",
                    data_schema=get_host_schema_config(self.data),
                    errors=errors,
                )

            except ModbusError as exc:
                _LOGGER.error(f"ModbusException: {exc}")
                errors["base"] = "modbus_error"
                errors["device"] = str(exc)
                return self.async_show_form(
                    step_id="user",
                    data_schema=get_host_schema_config(self.data),
                    errors=errors,
                )

            except AbortFlow:
                raise

            except Exception as exc:
                _LOGGER.error(f"Unexpected error in config flow: {exc}", exc_info=True)
                errors["base"] = "unknown"
                return self.async_show_form(
                    step_id="user",
                    data_schema=get_host_schema_config(self.data),
                    errors=errors,
                )

            else:
                versionsc = str(versionsc_raw)
                versionnbg = str(versionnbg_raw)
                _LOGGER.debug(f"Solvis hardware version: {versionnbg} / Solvis software version: {versionsc}")
                user_input["VERSIONSC"] = f"{versionsc[0]}.{versionsc[1:3]}.{versionsc[3:5]}"
                user_input["VERSIONNBG"] = f"{versionnbg[0]}.{versionnbg[1:3]}.{versionnbg[3:5]}"

            return await self.async_step_device()  # next step: device

        return self.async_show_form(
            step_id="user",
            data_schema=get_host_schema_config(self.data),
            errors=errors,
        )

    async def async_step_device(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the device step."""
        errors = {}
        if user_input is not None:
            try:
                self.data.update(user_input)
                validate_poll_rates(self.data)
                validate_system_products(self.data)
                apply_system_product_defaults(self.data)
                return await self.async_step_features()  # next step: features
            except vol.Invalid as exc:
                errors["base"] = str(exc)
                errors["device"] = exc.error_message

        return self.async_show_form(
            step_id="device",
            data_schema=get_solvis_devices(self.data),
            errors=errors,
        )

    async def async_step_features(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the feature step."""

        if user_input is None:  # before user inputs anything

            try:
                amount_hkr = await fetch_modbus_value(self.hass, 2, 1, self.data[CONF_HOST], self.data[CONF_PORT], device_version=int(self.data.get(DEVICE_VERSION, 0)))
                _LOGGER.debug(f"[config_flow > async_step_features] Register 2 read from Modbus: {amount_hkr}")
            except Exception:
                _LOGGER.warning("[config_flow > async_step_features] Got no value for register 2: setting default 1.")
                amount_hkr = 1

            self.data[CONF_OPTION_1] = amount_hkr > 1
            self.data[CONF_OPTION_2] = amount_hkr > 2

            _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_1 detected: {self.data[CONF_OPTION_1]}")
            _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_2 detected: {self.data[CONF_OPTION_2]}")

            return self.async_show_form(  # show form at first method call: user_input = None
                step_id="features",
                data_schema=get_solvis_modules(self.data),
            )

        self.data.update(user_input)

        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_1: {self.data[CONF_OPTION_1]}")
        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_2: {self.data[CONF_OPTION_2]}")
        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_3: {self.data[CONF_OPTION_3]}")
        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_4: {self.data[CONF_OPTION_4]}")
        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_5: {self.data[CONF_OPTION_5]}")
        _LOGGER.debug(f"[config_flow > async_step_features] CONF_OPTION_8: {self.data[CONF_OPTION_8]}")

        return await self.async_step_roomtempsensors()  # next step

    async def async_step_roomtempsensors(self, user_input: ConfigType | None = None) -> FlowResult:
        errors = {}
        if user_input is not None:  # user input something

            hkr1 = user_input["hkr1_room_temp_sensor"]
            _LOGGER.debug(f"[roomtempsensors] hkr1: {hkr1}")
            self.data[CONF_OPTION_6] = hkr1 == "1"
            self.data[CONF_OPTION_7] = hkr1 == "2"

            if "hkr2_room_temp_sensor" in user_input:
                hkr2 = user_input["hkr2_room_temp_sensor"]
                _LOGGER.debug(f"[roomtempsensors] hkr2: {hkr2}")
                self.data[CONF_OPTION_9] = hkr2 == "1"
                self.data[CONF_OPTION_10] = hkr2 == "2"
            else:
                self.data[CONF_OPTION_9] = False
                self.data[CONF_OPTION_10] = False

            if "hkr3_room_temp_sensor" in user_input:
                hkr3 = user_input["hkr3_room_temp_sensor"]
                _LOGGER.debug(f"[roomtempsensors] hkr3: {hkr3}")
                self.data[CONF_OPTION_11] = hkr3 == "1"
                self.data[CONF_OPTION_12] = hkr3 == "2"
            else:
                self.data[CONF_OPTION_11] = False
                self.data[CONF_OPTION_12] = False

            return await self.async_step_storage_type()

        return self.async_show_form(  # show form at first method call: user_input = None
            step_id="roomtempsensors",
            data_schema=get_solvis_roomtempsensors(self.data),
            errors=errors,
        )

    async def async_step_storage_type(self, user_input: ConfigType | None = None) -> FlowResult:
        if user_input is None:
            return self.async_show_form(
                step_id="storage_type",
                data_schema=get_storage_type_schema(self.data),
            )

        self.data.update(user_input)

        return await self.async_step_hkr_names()

    async def async_step_hkr_names(self, user_input: ConfigType | None = None) -> FlowResult:
        if user_input is not None:
            for key, val in list(user_input.items()):
                if val is None or val == "":
                    continue
                self.data[key] = val

            return self.async_create_entry(title=self.data[CONF_NAME], data=self.data)

        return self.async_show_form(
            step_id="hkr_names",
            data_schema=get_solvis_hkr_names(self.data),
            errors={},
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return SolvisOptionsFlow(config_entry)


class SolvisOptionsFlow(config_entries.OptionsFlow):
    VERSION = 3
    MINOR_VERSION = 0

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Init the ConfigFlow."""
        self.entry_id = config_entry.entry_id
        self.original_host = config_entry.data.get(CONF_HOST)
        self.original_port = config_entry.data.get(CONF_PORT)
        self.data = {**config_entry.data, **config_entry.options}

    async def _fetch_versions_from_existing_connection(self) -> tuple[int, int]:
        """Fetch version registers using the existing coordinator connection."""
        coordinator = self.hass.data.get(DOMAIN, {}).get(self.entry_id, {}).get(DATA_COORDINATOR)
        if coordinator is None:
            raise ModbusConnectionError("Missing coordinator for existing Modbus connection")

        client = getattr(coordinator, "modbus", None)
        if client is None:
            raise ModbusConnectionError("Missing Modbus client in coordinator")

        versions = []
        for reg in [32770, 32771]:
            data = await client.read_input_registers(address=reg, count=1)
            if not data:
                raise ModbusError(
                    f"Invalid response from Modbus for register {reg} at {self.original_host}:{self.original_port} (existing connection)"
                )
            value = int.from_bytes(data[0].to_bytes(2, "big"), "big", signed=True)
            versions.append(value)

        return versions[0], versions[1]

    async def async_step_init(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the initial step."""
        errors = {}
        _LOGGER.debug(f"Options flow values step init: {self.data!s}")

        if user_input is not None:
            self.data.update(user_input)
            try:
                same_connection_target = (
                    user_input[CONF_HOST] == self.original_host
                    and user_input[CONF_PORT] == self.original_port
                )
                coordinator_available = DATA_COORDINATOR in self.hass.data.get(DOMAIN, {}).get(self.entry_id, {})

                if (
                    same_connection_target
                    and coordinator_available
                ):
                    versionsc_raw, versionnbg_raw = await self._fetch_versions_from_existing_connection()
                else:
                    versionsc_raw, versionnbg_raw = await fetch_modbus_value(self.hass, [32770, 32771], 1, user_input[CONF_HOST], user_input[CONF_PORT])

            except (ModbusConnectionError, ModbusTimeoutError) as exc:
                _LOGGER.error(f"ConnectionException: {exc}")
                errors["base"] = "cannot_connect"
                errors["device"] = str(exc)
                return self.async_show_form(
                    step_id="init",
                    data_schema=get_host_schema_options(self.data),
                    errors=errors,
                )

            except ModbusError as exc:
                _LOGGER.error(f"ModbusException: {exc}")
                errors["base"] = "modbus_error"
                errors["device"] = str(exc)
                return self.async_show_form(
                    step_id="init",
                    data_schema=get_host_schema_options(self.data),
                    errors=errors,
                )

            except Exception as exc:
                errors["base"] = "unknown"
                errors["device"] = str(exc)
                return self.async_show_form(
                    step_id="init",
                    data_schema=get_host_schema_options(self.data),
                    errors=errors,
                )

            else:
                versionsc = str(versionsc_raw)
                versionnbg = str(versionnbg_raw)
                _LOGGER.debug(f"Solvis hardware version: {versionnbg} / Solvis software version: {versionsc}")
                user_input["VERSIONSC"] = f"{versionsc[0]}.{versionnbg[1:3]}.{versionsc[3:5]}"
                user_input["VERSIONNBG"] = f"{versionnbg[0]}.{versionnbg[1:3]}.{versionnbg[3:5]}"

            return await self.async_step_device()

        return self.async_show_form(
            step_id="init",
            data_schema=get_host_schema_options(self.data),
            errors=errors,
        )

    async def async_step_device(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the device step."""
        errors = {}
        _LOGGER.debug(f"Options flow values step device: {self.data!s}")
        if user_input is not None:
            try:
                self.data.update(user_input)
                validate_poll_rates(self.data)
                validate_system_products(self.data)
                defaults = dict(self.data)
                apply_system_product_defaults(defaults)
                for key, value in defaults.items():
                    self.data.setdefault(key, value)
                return await self.async_step_features()

            except vol.Invalid as exc:
                errors["base"] = str(exc)
                errors["device"] = exc.error_message

        return self.async_show_form(
            step_id="device",
            data_schema=get_solvis_devices_options(self.data),
            errors=errors,
        )

    async def async_step_features(self, user_input: ConfigType | None = None) -> FlowResult:
        """Handle the feature step."""
        _LOGGER.debug(f"Options flow values step features: {self.data!s}")

        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_roomtempsensors()  # next step

        return self.async_show_form(
            step_id="features",
            data_schema=get_solvis_modules(self.data),
        )

    async def async_step_roomtempsensors(self, user_input: ConfigType | None = None) -> FlowResult:
        errors = {}
        if user_input is not None:  # user input something

            hkr1 = user_input["hkr1_room_temp_sensor"]
            _LOGGER.debug(f"[roomtempsensors] hrk1: {hkr1}")
            self.data[CONF_OPTION_6] = hkr1 == "1"
            self.data[CONF_OPTION_7] = hkr1 == "2"

            if "hkr2_room_temp_sensor" in user_input:
                hkr2 = user_input["hkr2_room_temp_sensor"]
                _LOGGER.debug(f"[roomtempsensors] hrk2: {hkr2}")
                self.data[CONF_OPTION_9] = hkr2 == "1"
                self.data[CONF_OPTION_10] = hkr2 == "2"
            else:
                self.data[CONF_OPTION_9] = False
                self.data[CONF_OPTION_10] = False

            if "hkr3_room_temp_sensor" in user_input:
                hkr3 = user_input["hkr3_room_temp_sensor"]
                _LOGGER.debug(f"[roomtempsensors] hrk3: {hkr3}")
                self.data[CONF_OPTION_11] = hkr3 == "1"
                self.data[CONF_OPTION_12] = hkr3 == "2"
            else:
                self.data[CONF_OPTION_11] = False
                self.data[CONF_OPTION_12] = False

            return await self.async_step_storage_type()

        return self.async_show_form(  # show form at first method call: user_input = None
            step_id="roomtempsensors",
            data_schema=get_solvis_roomtempsensors_options(self.data),
            errors=errors,
        )

    async def async_step_storage_type(self, user_input: ConfigType | None = None) -> FlowResult:
        if user_input is None:
            return self.async_show_form(
                step_id="storage_type",
                data_schema=get_storage_type_schema(self.data),
            )
        self.data.update(user_input)

        # Persist the new values to entry.data as well: setup reads entry.data and the update
        # listener (which merges options into data) is not registered while setup is failing/retrying.
        entry = self.hass.config_entries.async_get_entry(self.entry_id)
        if entry is not None and entry.state is not config_entries.ConfigEntryState.LOADED:
            self.hass.config_entries.async_update_entry(entry, data={**entry.data, **self.data})
            self.hass.config_entries.async_schedule_reload(entry.entry_id)

        return self.async_create_entry(title=self.data[CONF_NAME], data=self.data)
