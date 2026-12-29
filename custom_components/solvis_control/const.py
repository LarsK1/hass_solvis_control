"""Definition of constants for the Solvis Control integration.

Version: v2.1.3 # x-release-please-version
"""

from dataclasses import dataclass
from enum import IntEnum

from homeassistant.components.sensor import SensorStateClass

DOMAIN = "solvis_control"

CONF_NAME = "name"
CONF_HOST = "host"
CONF_PORT = "port"
MAC = "mac"

DEVICE_VERSION = "device_version"
CONF_SYSTEM_PRODUCTS = "system_products"
POLL_RATE_DEFAULT = "poll_rate_default"
POLL_RATE_SLOW = "poll_rate_slow"
POLL_RATE_HIGH = "poll_rate_high"

LATEST_SW_VERSION_SC3 = "3.24.00"
LATEST_SW_VERSION_SC2 = "2.05.08"
LATEST_SW_VERSION = LATEST_SW_VERSION_SC3


# Option attributes to make certain values configurable
CONF_OPTION_1 = "hkr2"  # HKR 2
CONF_OPTION_2 = "hkr3"  # HKR 3
CONF_OPTION_3 = "solar collector"  # Solar collector
CONF_OPTION_4 = "heat pump"  # heat pump
CONF_OPTION_5 = "heat_meter"  # heat meter
CONF_OPTION_6 = "hkr1_room_temperature_sensor"  # HKR1 room temperature sensor read
CONF_OPTION_7 = "hkr1_write_room_temperature_sensor"  # HKR1 room temperature sensor write
CONF_OPTION_8 = "pv2heat"  # pv2heat
CONF_OPTION_9 = "hkr2_room_temperature_sensor"  # HKR2 room temperature sensor read
CONF_OPTION_10 = "hkr2_write_room_temperature_sensor"  # HKR2 room temperature sensor write
CONF_OPTION_11 = "hkr3_room_temperature_sensor"  # HKR3 room temperature sensor read
CONF_OPTION_12 = "hkr3_write_room_temperature_sensor"  # HKR3 room temperature sensor write
CONF_OPTION_13 = "storage_type"
CONF_UNKNOWN_SENSORS = "unknown_sensors"
CONF_BURNER_POWER_THERMAL_MAX = "burner_power_thermal_max"

CONF_HKR1_NAME = "hkr1_name"
CONF_HKR2_NAME = "hkr2_name"
CONF_HKR3_NAME = "hkr3_name"

DATA_COORDINATOR = "coordinator"
MANUFACTURER = "Solvis"
PORT = 502


class SolvisDeviceVersion(IntEnum):
    """Enum for device versions."""

    SC2 = 2
    SC3 = 1


SOLVIS_SYSTEM_PRODUCTS = {
    "solvis_ben": "SolvisBen",
    "solvis_max": "SolvisMax",
    "solvis_leo": "SolvisLeo",
    "solvis_lino": "SolvisLino",
    "solvis_bruno": "SolvisBruno",
    "solvis_lea_pro": "SolvisLea Pro",
    "solvis_mia": "SolvisMia",
    "solvis_pia": "SolvisPia",
    "solvis_gas_burner": "Gas-Brennwert",
    "solvis_oil_burner": "Öl-Brennwert",
    "solvis_district_heating": "Fernwärme",
    "solvis_solar_thermal": "Solarthermie",
    "solvis_tim": "SolvisTim 3 kW",
    "solvis_tim_6kw": "SolvisTim 6 kW",
    "solvis_tom": "SolvisTom",
    "solvis_fireplace_pellet": "Kaminofen / Pelletkessel",
    "solvis_fresh_water": "Frischwassersystem",
}

SOLVIS_PRODUCT_STORAGE_FAMILIES: dict[str, tuple[str, ...]] = {
    "solvis_ben": ("SolvisBen",),
    "solvis_max": ("SolvisMax",),
    "solvis_lino": ("SolvisBen", "SolvisMax"),
    "solvis_bruno": ("SolvisBen", "SolvisMax"),
    "solvis_leo": ("SolvisLeo",),
    "solvis_lea_pro": ("SolvisLeo", "SolvisBen", "SolvisMax"),
    "solvis_mia": ("SolvisBen", "SolvisMax"),
    "solvis_pia": ("SolvisLeo", "SolvisBen", "SolvisMax"),
    "solvis_gas_burner": ("SolvisBen", "SolvisMax"),
    "solvis_oil_burner": ("SolvisBen", "SolvisMax"),
    "solvis_district_heating": ("SolvisMax",),
    "solvis_solar_thermal": ("SolvisLeo", "SolvisBen", "SolvisMax"),
    "solvis_tim": ("SolvisLeo", "SolvisBen", "SolvisMax"),
    "solvis_tim_6kw": ("SolvisMax",),
    "solvis_tom": ("SolvisLeo", "SolvisBen", "SolvisMax"),
    "solvis_fireplace_pellet": ("SolvisBen", "SolvisMax"),
    "solvis_fresh_water": ("SolvisLeo", "SolvisBen", "SolvisMax"),
}

SOLVIS_HEATPUMP_PRODUCTS = ("solvis_leo", "solvis_lea_pro", "solvis_mia", "solvis_pia")
SOLVIS_BURNER_PRODUCTS = ("solvis_gas_burner", "solvis_oil_burner")
SOLVIS_SOLID_FUEL_PRODUCTS = ("solvis_lino", "solvis_bruno", "solvis_fireplace_pellet")
SOLVIS_PV2HEAT_PRODUCTS = ("solvis_tim", "solvis_tim_6kw", "solvis_tom")
SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS = (
    *SOLVIS_BURNER_PRODUCTS,
    *SOLVIS_SOLID_FUEL_PRODUCTS,
    "solvis_district_heating",
)
SOLVIS_SOLAR_PRODUCTS = ("solvis_solar_thermal",)


@dataclass
class ModbusFieldConfig:
    name: str
    address: int
    unit: str | None
    device_class: str | None
    state_class: str | None
    multiplier: float = 0.1
    absolute_value: bool = False

    register: int = 1
    # 1 = INPUT, 2 = HOLDING

    entity_category: str = None

    enabled_by_default: bool = True
    # Option to disable entitiy by default

    edit: bool = False
    # Allows entities to be set to editable

    range_data: tuple = None
    # Assigns a range for number entities input_type = 2

    step_size: float = None

    options: tuple = None
    # Assigns possible potions for select entities input_type = 1

    conf_option: int | tuple = 0
    # Assign CONF_OPTION to entities

    input_type: int = 0
    # Configuration for which state class a register belongs to
    # Possibilities:
    # sensor (0), select (1), number (2), switch (3), binary_sensor (4), update (5)

    data_processing: int = 0
    # Option to further process data
    # 0: no processing
    # 1: version string split for version sc & version nbg, registers 32770 & 32771
    # 2: special conversion for S18 on SC2, register 33041
    # 3: special conversion for S17 on SC2, register 33040
    # 4: special conversion for digin_error, register 33045
    # 5: convert minutes since midnight to HH:MM for SC3 solar time windows

    supported_version: int = 0
    # Supported Version
    # 0: SC2 & SC3, 1: SC3, 2: SC2

    poll_rate: int = 0
    # 0: default, 1: slow, 2: high

    poll_time: int = 0
    # Internal variable to store the value of the last poll
    # Don't change

    byte_swap: int = 0
    # endianness (byte_order)
    # 0: big endian (default), 1: little endian

    raw_unsigned: bool = False

    suggested_precision: int | None = 1

    required_products: tuple[str, ...] = ()
    # At least one of these selected system products is required

    required_product_groups: tuple[tuple[str, ...], ...] = ()
    # Each group requires at least one selected product; all groups must match


# Naming Scheme
# [heating_circuit]_[parameter]_[solvis_name]
# [heating_circuit] = hkr1 / hkr2 / hkr3 / empty, if applicable
# [parameter] = description & name of sensor, each word seperated with an underscore [hot_water_temp]
# [solvis_name] = if applicable add Solvis own Name of entity, letters in lowercase (due to hass), numbers without a leading zero. [s12, o1]
# Example: hkr1_flow_water_temp_s12

REGISTERS = [
    ModbusFieldConfig(  # Number of HKR
        name="hkr_number",
        address=2,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        multiplier=1,
        suggested_precision=0,
        poll_rate=1,
    ),
    ModbusFieldConfig(  # ZirkulationBetriebsart
        name="circulation_operating_mode",
        address=2049,
        unit=None,
        device_class=None,
        state_class=None,
        multiplier=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Analog Out 1 Status (the status of Analog Out O1 = burner_modulation_O1)
        name="burner_modulation_o1_status",
        address=3840,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        multiplier=1,
        required_products=SOLVIS_BURNER_PRODUCTS,
    ),
    ModbusFieldConfig(  # Analog Out 2 Status
        name="solar_pump_primary_o2_status",
        address=3845,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        conf_option=3,
        multiplier=1,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Analog Out 3 Status
        name="solar_pump_secondary_o3_status",
        address=3850,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        conf_option=3,
        multiplier=1,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Analog Out 4 Status
        name="heatpump_charging_pump_o4_status",
        address=3855,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        conf_option=4,
        multiplier=1,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # Analog Out 5 Status
        name="warm_water_pump_o5_status",
        address=3860,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        multiplier=1,
    ),
    ModbusFieldConfig(  # Analog Out 6 Status
        name="analog_out_o6_status",
        address=3865,
        enabled_by_default=False,
        device_class=None,
        unit=None,
        state_class=None,
        entity_category="diagnostic",
        poll_time=0,
        multiplier=1,
    ),
    ModbusFieldConfig(  # VersionSC
        name="version_sc",
        address=32770,
        unit=None,
        device_class=None,
        state_class=None,
        multiplier=1,
        entity_category="diagnostic",
        input_type=5,
        poll_rate=1,
        poll_time=0,
        suggested_precision=None,
    ),
    ModbusFieldConfig(  # VersionNBG
        name="version_nbg",
        address=32771,
        unit=None,
        device_class=None,
        state_class=None,
        multiplier=1,
        entity_category="diagnostic",
        input_type=5,
        poll_rate=1,
        poll_time=0,
        suggested_precision=None,
    ),
    ModbusFieldConfig(  # Warmwasserpuffer
        name="warm_water_buffer_temp_s1",
        address=33024,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Warmwassertemperatur
        name="warm_water_temp_s2",
        address=33025,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Speicherreferenztemperatur
        name="storage_reference_temp_s3",
        address=33026,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Heizungspuffertemperatur oben
        name="heating_buffer_upper_temp_s4",
        address=33027,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        absolute_value=True,
        poll_time=0,
    ),
    ModbusFieldConfig(
        name="solar_flow_secondary_temp_s5",
        address=33028,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=3,
        poll_time=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(
        name="solar_return_secondary_temp_s6",
        address=33029,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=3,
        poll_time=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(
        name="solar_flow_primary_temp_s7",
        address=33030,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=3,
        poll_time=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(
        name="solar_collector_temp_s8",
        address=33031,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=3,
        poll_time=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Heizungspuffertemperatur unten
        name="heating_buffer_lower_temp_s9",
        address=33032,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        absolute_value=True,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Außentemperatur
        name="outdoor_air_temp_s10",
        address=33033,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Zirkulationstemperatur
        name="circulation_temp_s11",
        address=33034,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Vorlauftemperatur HKR1
        name="hkr1_flow_water_temp_s12",
        address=33035,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Vorlauftemperatur HKR2
        name="hkr2_flow_water_temp_s13",
        address=33036,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # S14: Vorlauftemperatur WP / Lino / Fremdkessel, Mischertemp
        name="temp_s14",
        address=33037,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        enabled_by_default=False,
        poll_time=0,
        required_products=(*SOLVIS_HEATPUMP_PRODUCTS, *SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS),
    ),
    ModbusFieldConfig(  # Kaltwassertemperatur
        name="cold_water_temp_s15",
        address=33038,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
    ),
    ModbusFieldConfig(  # S16: Vorlauf HK3, Festbrennstoffkessel, Kollektor 2
        name="temp_s16",
        address=33039,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        enabled_by_default=False,
        poll_time=0,
    ),
    ModbusFieldConfig(  # S17
        name="solar_volume_flow_s17",
        address=33040,
        unit="L/h",
        device_class="volume_flow_rate",
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        conf_option=3,
        poll_time=0,
        suggested_precision=0,
        supported_version=1,  # SC3
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # S17
        name="solar_volume_flow_s17",
        address=33040,
        unit="L/min",
        device_class="volume_flow_rate",
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        conf_option=3,
        poll_time=0,
        data_processing=3,
        supported_version=2,  # SC2
    ),
    ModbusFieldConfig(  # Volumenstrom Warmwasser S18
        name="warm_water_volume_flow_s18",
        address=33041,
        unit="L/min",
        device_class="volume_flow_rate",
        state_class=SensorStateClass.MEASUREMENT,
        supported_version=1,  # SC3
        poll_time=0,
    ),
    ModbusFieldConfig(  # Volumenstrom Warmwasser S18
        name="warm_water_volume_flow_s18",
        address=33041,
        unit="L/min",
        device_class="volume_flow_rate",
        state_class=SensorStateClass.MEASUREMENT,
        supported_version=2,  # SC2
        data_processing=2,
        multiplier=1,
        poll_time=0,
    ),
    ModbusFieldConfig(
        name="digin_error",
        address=33045,
        unit=None,
        device_class=None,
        state_class=None,
        multiplier=1,
        entity_category="diagnostic",
        poll_time=0,
        suggested_precision=0,
        data_processing=4,
        input_type=4,
    ),
    ModbusFieldConfig(  # A01 Pumpe Zirkulation
        name="circulation_pump_a1",
        address=33280,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A02 Wärmepumpe Ladepumpe
        name="heatpump_charging_pump_a2",
        address=33281,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        poll_time=0,
        input_type=4,
        conf_option=4,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # A03 Pumpe HKR 1
        name="hkr1_pump_a3",
        address=33282,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A04 Pumpe HKR 2
        name="hkr2_pump_a4",
        address=33283,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=1,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A05 Pumpe HKR 3
        name="hkr3_pump_a5",
        address=33284,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=2,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A06 HKR3 Mischer auf
        name="hkr3_mixer_heating_circuit_open_a6",
        address=33285,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=2,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A07  HKR3 Mischer zu
        name="hkr3_mixer_heating_circuit_close_a7",
        address=33286,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=2,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A8 Mischer Heizkreis 1 auf
        name="hkr1_mixer_heating_circuit_open_a8",
        address=33287,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        poll_time=0,
        unit=None,
        # multiplier=0.001,
        multiplier=1,
        input_type=4,
    ),
    ModbusFieldConfig(  # A9 Mischer Heizkreis 1 zu
        name="hkr1_mixer_heating_circuit_close_a9",
        address=33288,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        poll_time=0,
        unit=None,
        multiplier=1,
        input_type=4,
    ),
    ModbusFieldConfig(  # A10 HKR2 Mischer auf
        name="hkr2_mixer_heating_circuit_open_a10",
        address=33289,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=1,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A11 HKR2 Mischer zu
        name="hkr2_mixer_heating_circuit_close_a11",
        address=33290,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=1,
        poll_time=0,
        input_type=4,
    ),
    ModbusFieldConfig(  # A12 Brennerstatus
        name="burner_status_a12",  # maybe also valve for remote heat, depending on config
        address=33291,
        unit=None,
        multiplier=1,
        byte_swap=1,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
        input_type=4,
        supported_version=1,
        required_products=SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS,
    ),
    ModbusFieldConfig(  # A12 Brennerstatus
        name="burner_status_a12",  # maybe also valve for remote heat, depending on config
        address=33291,
        unit=None,
        multiplier=1,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        poll_time=0,
        input_type=4,
        supported_version=2,
    ),
    ModbusFieldConfig(  # A13 Heizstab Stufe 2 & 3
        name="heatpump_heating_rod_level_2_3_a13",
        address=33292,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        byte_swap=1,
        conf_option=4,
        poll_time=0,
        input_type=4,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # Umschaltventil Wärmepumpe A14
        name="heatpump_switching_valve_a14",
        address=33293,
        unit=None,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        conf_option=4,
        poll_time=0,
        byte_swap=1,
        multiplier=1,
        input_type=4,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(
        name="burner_modulation_o1",
        address=33294,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        conf_option=0,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
        required_products=SOLVIS_BURNER_PRODUCTS,
    ),  #  Added with #144
    ModbusFieldConfig(
        name="solar_pump_primary_o2",
        address=33295,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        conf_option=3,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),  #  Added with #144
    ModbusFieldConfig(
        name="solar_pump_secondary_o3",
        address=33296,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        conf_option=3,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),  #  Added with #144
    ModbusFieldConfig(
        name="heatpump_charging_pump_o4",
        address=33297,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        conf_option=4,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),  #  Added with #144
    ModbusFieldConfig(
        name="warm_water_pump_o5",
        address=33298,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        conf_option=0,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
    ),  #  Added with #144
    ModbusFieldConfig(
        name="analog_out_o6",
        address=33299,
        unit="%",
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=1,
        enabled_by_default=False,
        conf_option=0,
        input_type=0,
        poll_time=0,
        suggested_precision=0,
    ),  #  Added with #144
    ModbusFieldConfig(  # Wärmemenge Solaranlage - see #173
        name="solar_energy",
        address=33536,
        device_class="energy",
        unit="kWh",
        state_class=SensorStateClass.TOTAL_INCREASING,
        absolute_value=True,
        poll_time=0,
        multiplier=10,
        suggested_precision=0,
        poll_rate=1,
        conf_option=3,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Wärmemenge Wärmeerzeuger 1 / Wärmepumpe - see #115, #173, #314
        name="heatpump_energy_thermal",
        address=33537,
        unit="kWh",
        device_class="energy",
        state_class=SensorStateClass.TOTAL_INCREASING,
        multiplier=10,
        absolute_value=True,
        poll_rate=1,
        poll_time=0,
        suggested_precision=0,
        conf_option=4,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # Wärmemenge Wärmeerzeuger 2 / Brenner - see #116, #173
        name="burner_energy_thermal",
        address=33538,
        device_class="energy",
        unit="kWh",
        state_class=SensorStateClass.TOTAL_INCREASING,
        absolute_value=True,
        poll_time=0,
        multiplier=10,
        suggested_precision=0,
        poll_rate=1,
        required_products=SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS,
    ),
    ModbusFieldConfig(  # To be verified: Wärmemenge PV2Heat - see #54, #173
        name="pv2heat_energy",
        address=33539,
        unit="kWh",
        device_class="energy",
        state_class=SensorStateClass.TOTAL_INCREASING,
        poll_time=0,
        multiplier=10,  # Solvis doc states "1"
        suggested_precision=0,
        conf_option=8,
        required_products=SOLVIS_PV2HEAT_PRODUCTS,
    ),
    ModbusFieldConfig(  # Wärmemenge Warmwasser - see #173
        name="warm_water_energy",
        address=33540,
        device_class="energy",
        unit="kWh",
        state_class=SensorStateClass.TOTAL_INCREASING,
        absolute_value=True,
        poll_time=0,
        multiplier=10,  # Solvis doc states "1"
        suggested_precision=0,
        poll_rate=1,
    ),
    ModbusFieldConfig(  # Wärmemenge Heizkreise - see #173
        name="heating_circuits_energy",
        address=33541,
        device_class="energy",
        unit="kWh",
        state_class=SensorStateClass.TOTAL_INCREASING,
        absolute_value=True,
        poll_time=0,
        multiplier=10,
        suggested_precision=0,
        poll_rate=1,
        supported_version=1,
    ),
    ModbusFieldConfig(  # aktuelle Leistung Wärmeerzeuger 2 (thermisch)
        name="heat_generator_2_power_thermal",
        address=33546,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=0,  # might be changed later
        poll_time=0,
        poll_rate=2,
        supported_version=1,
        required_products=SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS,
    ),
    ModbusFieldConfig(  # aktuelle Leistung Wärmeerzeuger 2 (elektrisch)
        name="heat_generator_2_power_electric",
        address=33547,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        conf_option=0,
        poll_time=0,
        poll_rate=2,
        supported_version=1,
        required_products=SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS,
    ),
    ModbusFieldConfig(  # to be verified: PV2Heat Leistung elektrisch
        name="pv2heat_power_electric",
        address=33548,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        edit=False,
        poll_time=0,
        conf_option=8,
        required_products=SOLVIS_PV2HEAT_PRODUCTS,
    ),
    ModbusFieldConfig(  # aktuelle Leistung Warmwasser (thermisch)
        name="warm_water_power",
        address=33549,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        conf_option=0,
        poll_time=0,
        poll_rate=2,
        supported_version=1,
    ),
    ModbusFieldConfig(  # Wärmemengenzähler Leistung
        name="heat_meter_power_thermal",
        address=33550,
        unit="kW",
        state_class=SensorStateClass.MEASUREMENT,
        device_class="power",
        poll_time=0,
        conf_option=5,
    ),  # Added with #121
    ModbusFieldConfig(  # Laufzeit Solarpumpe 1
        name="solar_pump_primary_runtime",
        address=33552,
        unit="h",
        multiplier=1,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        absolute_value=True,
        conf_option=3,
        poll_time=0,
        poll_rate=1,
        suggested_precision=0,
        supported_version=1,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Laufzeit Solarpumpe 2
        name="solar_pump_secondary_runtime",
        address=33553,
        unit="h",
        multiplier=1,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        absolute_value=True,
        conf_option=3,
        poll_time=0,
        poll_rate=1,
        suggested_precision=0,
        supported_version=1,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Meldungen Anzahl
        name="messages_number",
        address=33792,
        unit=None,
        device_class=None,
        state_class=None,
        entity_category="diagnostic",
        multiplier=1,
        conf_option=0,
        poll_time=0,
        poll_rate=1,
    ),
    ModbusFieldConfig(  # WP hybrid Warmwasser Bivalenztemperatur
        name="heatpump_hybrid_warm_water_bivalence_temp",
        address=838,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        input_type=0,  # holding register is read only :(
        range_data=(-20, 40),
        poll_time=0,
        poll_rate=1,
        conf_option=4,
        required_product_groups=(SOLVIS_HEATPUMP_PRODUCTS, SOLVIS_BURNER_PRODUCTS),
    ),
    ModbusFieldConfig(  # WP hybrid Heizung Bivalenztemperatur
        name="heatpump_hybrid_heating_bivalence_temp",
        address=839,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        input_type=0,  # holding register is read only :(
        range_data=(-20, 20),
        poll_time=0,
        poll_rate=1,
        conf_option=4,
        required_product_groups=(SOLVIS_HEATPUMP_PRODUCTS, SOLVIS_BURNER_PRODUCTS),
    ),
    ModbusFieldConfig(  # Warmwasser Solltemperatur
        name="warm_water_target_temp",
        address=2305,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(10, 65),
        poll_time=0,
    ),
    ModbusFieldConfig(  # Warmwasser Nachheizung
        name="warm_water_reheat",
        address=2322,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=1,
        input_type=3,
        register=2,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Warmwasser Vorrang
        name="hkr1_warm_water_priority",
        address=2817,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        input_type=3,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Betriebsart
        name="hkr1_operating_mode",
        address=2818,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        options=("2", "3", "4", "5", "6", "7"),
        input_type=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Vorlaufart
        name="hkr1_flow_type",
        address=2819,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        poll_rate=1,
        poll_time=0,
        input_type=0,
    ),
    ModbusFieldConfig(  # HKR1 Fix Temperatur Tag
        name="hkr1_fix_day_temp",
        address=2820,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        input_type=2,
        range_data=(5, 75),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Fix Vorlauf Nacht
        name="hkr1_fix_reduction_temp",
        address=2821,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 75),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Heizkurve Tag Temp. 1
        name="hkr1_heating_curve_day_temp_1",
        address=2822,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 50),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Heizkurve Tag Temp. 2
        name="hkr1_heating_curve_day_temp_2",
        address=2823,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Heizkurve Tag Temp. 3
        name="hkr1_heating_curve_day_temp_3",
        address=2824,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Heizkurve Absenkung
        name="hkr1_heating_curve_reduction_temp",
        address=2825,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR1 Heizkurve Steilheit
        name="hkr1_heating_curve_slope",
        address=2826,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=0.01,
        edit=True,
        input_type=2,
        range_data=(0.2, 2.5),
        step_size=0.05,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Warmwasser Vorrang
        name="hkr2_warm_water_priority",
        address=3073,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        input_type=3,
        conf_option=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Betriebsart
        name="hkr2_operating_mode",
        address=3074,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        options=("2", "3", "4", "5", "6", "7"),
        conf_option=1,
        input_type=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Vorlaufart
        name="hkr2_flow_type",
        address=3075,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        conf_option=1,
        poll_rate=1,
        poll_time=0,
        input_type=0,
    ),
    ModbusFieldConfig(  # HKR2 Fix Vorlauf Tag
        name="hkr2_fix_day_temp",
        address=3076,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 75),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Fix Vorlauf Nacht
        name="hkr2_fix_reduction_temp",
        address=3077,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 75),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Heizkurve Tag Temp. 1
        name="hkr2_heating_curve_day_temp_1",
        address=3078,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 50),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Heizkurve Tag Temp. 2
        name="hkr2_heating_curve_day_temp_2",
        address=3079,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Heizkurve Tag Temp. 3
        name="hkr2_heating_curve_day_temp_3",
        address=3080,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Heizkurve Absenkung
        name="hkr2_heating_curve_reduction_temp",
        address=3081,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR2 Heizkurve Steilheit
        name="hkr2_heating_curve_slope",
        address=3082,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=0.01,
        edit=True,
        input_type=2,
        range_data=(0.2, 2.5),
        conf_option=1,
        step_size=0.05,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Warmwasser Vorrang
        name="hkr3_warm_water_priority",
        address=3329,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        input_type=3,
        conf_option=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Betriebsart
        name="hkr3_operating_mode",
        address=3330,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        options=("2", "3", "4", "5", "6", "7"),
        conf_option=2,
        input_type=1,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Vorlaufart
        name="hkr3_flow_type",
        address=3331,
        unit=None,
        device_class=None,
        state_class=None,
        register=2,
        multiplier=1,
        conf_option=2,
        poll_rate=1,
        poll_time=0,
        input_type=0,
    ),
    ModbusFieldConfig(  # HKR3 Fix Vorlauf Tag
        name="hkr3_fix_day_temp",
        address=3332,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        range_data=(5, 75),
        conf_option=2,
        input_type=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Fix Vorlauf Nacht
        name="hkr3_fix_reduction_temp",
        address=3333,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 75),
        conf_option=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Heizkurve Tag Temp. 1
        name="hkr3_heating_curve_day_temp_1",
        address=3334,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 50),
        conf_option=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Heizkurve Tag Temp. 2
        name="hkr3_heat_curve_day_temp_2",
        address=3335,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Heizkurve Tag Temp. 3
        name="hkr3_heating_curve_day_temp_3",
        address=3336,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=2,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Heizkurve Absenkung
        name="hkr3_heating_curve_reduction_temp",
        address=3337,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=1,
        edit=True,
        input_type=2,
        range_data=(5, 30),
        conf_option=2,
        poll_time=0,
    ),
    ModbusFieldConfig(  # HKR3 Heizkurve Steilheit
        name="hkr3_heating_curve_slope",
        address=3338,
        unit=None,
        device_class=None,
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        multiplier=0.01,
        edit=True,
        input_type=2,
        range_data=(0.2, 2.5),
        conf_option=2,
        step_size=0.05,
        poll_rate=1,
        poll_time=0,
    ),
    ModbusFieldConfig(  # Solarleistung
        name="solar_power",
        address=33543,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        edit=False,
        conf_option=3,
        poll_time=0,
        supported_version=1,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    ),
    ModbusFieldConfig(  # Wärmepumenleistung - Leistungsabgabe thermisch
        name="heatpump_power_output_thermal",
        address=33544,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        edit=False,
        conf_option=4,
        poll_time=0,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # elektrische Wärmepumenleistung - Leistungsaufnahme elektrisch
        name="heatpump_power_input_electric",
        address=33545,
        unit="kW",
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        edit=False,
        conf_option=4,
        poll_time=0,
        required_products=SOLVIS_HEATPUMP_PRODUCTS,
    ),
    ModbusFieldConfig(  # Raumtemperatur_HKR1 type sensor > READ
        name="hkr1_room_temp",
        address=34304,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        range_data=(0, 40),
        poll_time=0,
        conf_option=6,
    ),
    ModbusFieldConfig(  # Raumtemperatur_HKR1 type number > WRITE
        name="hkr1_room_temp_write",
        address=34304,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        input_type=2,  # number
        # edit=True,  # writeable | not needed - see hkr1_fix_day_temp
        register=2,
        range_data=(0, 40),
        poll_time=0,
        conf_option=7,
    ),
    ModbusFieldConfig(  # Raumtemperatur HKR2 - readonly
        name="hkr2_room_temp",
        address=34305,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        range_data=(0, 40),
        conf_option=(1, 9),
        poll_time=0,
    ),
    ModbusFieldConfig(  # Raumtemperatur HKR2 - writeable
        name="hkr2_room_temp_write",
        address=34305,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        range_data=(0, 40),
        conf_option=(1, 10),
        poll_time=0,
        input_type=2,
        # edit=True,  # writeable | not needed - see hkr1_fix_day_temp
    ),
    ModbusFieldConfig(  # Raumtemperatur_HKR3 - read only
        name="hkr3_room_temp",
        address=34306,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        range_data=(0, 40),
        conf_option=(2, 11),
        poll_time=0,
    ),
    ModbusFieldConfig(  # Raumtemperatur_HKR3 - write
        name="hkr3_room_temp_write",
        address=34306,
        unit="°C",
        device_class="temperature",
        state_class=SensorStateClass.MEASUREMENT,
        register=2,
        range_data=(0, 40),
        conf_option=(2, 12),
        poll_time=0,
        # edit=True,
        input_type=2,
    ),
]


def _sc3_number_field(
    name: str,
    address: int,
    unit: str | None,
    range_data: tuple[float | int, float | int],
    *,
    conf_option: int = 0,
    device_class: str | None = None,
    multiplier: float = 1,
    step_size: float = 1,
    required_products: tuple[str, ...] = (),
) -> ModbusFieldConfig:
    """Create a writable SC3-only holding-register number."""
    return ModbusFieldConfig(
        name=name,
        address=address,
        unit=unit,
        device_class=device_class,
        state_class=SensorStateClass.MEASUREMENT,
        multiplier=multiplier,
        register=2,
        edit=True,
        range_data=range_data,
        step_size=step_size,
        conf_option=conf_option,
        input_type=2,
        supported_version=1,
        poll_rate=1,
        required_products=required_products,
    )


REGISTERS.extend(
    _sc3_number_field(
        name,
        address,
        "%",
        (0, 100),
        conf_option=3,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    )
    for name, address in (
        ("solar_secondary_pump_speed_max", 1542),
        ("solar_secondary_pump_speed_min", 1543),
        ("solar_primary_pump_speed_max", 1798),
        ("solar_primary_pump_speed_min", 1799),
    )
)

_VACATION_NUMBER_FIELDS = (
    ("vacation_home_temp", 0, "°C", (0, 30), 1, "temperature", 1),
    ("vacation_home_duration", 1, "d", (0, 31), 1, None, 1),
    ("vacation_home_heating_start", 2, "h", (0, 23.75), 0.25, None, 0.25),
    ("vacation_home_heating_stop", 3, "h", (0, 23.75), 0.25, None, 0.25),
    ("vacation_away_temp", 4, "°C", (0, 30), 1, "temperature", 1),
    ("vacation_away_return_day", 5, None, (1, 31), 1, None, 1),
    ("vacation_away_return_month", 6, None, (1, 12), 1, None, 1),
    ("vacation_away_return_year", 7, None, (2006, 2099), 1, None, 1),
)

for _circuit, _base_address, _conf_option in (
    ("hkr1", 2852, 0),
    ("hkr2", 3108, 1),
    ("hkr3", 3364, 2),
):
    REGISTERS.extend(
        _sc3_number_field(
            f"{_circuit}_{_name}",
            _base_address + _offset,
            _unit,
            _range,
            conf_option=_conf_option,
            device_class=_device_class,
            multiplier=_multiplier,
            step_size=_step,
        )
        for _name, _offset, _unit, _range, _step, _device_class, _multiplier in _VACATION_NUMBER_FIELDS
    )

_SC3_SENSOR_DEVICE_CLASSES = {
    "°C": "temperature",
    "K": "temperature_delta",
    "s": "duration",
    "min": "duration",
    "h": "duration",
    "d": "duration",
    "L/h": "volume_flow_rate",
    "L/min": "volume_flow_rate",
    "bar": "pressure",
    "V": "voltage",
    "mV": "voltage",
    "kW": "power",
}


def _sc3_sensor_device_class(unit: str | None) -> str | None:
    """Return the Home Assistant device class for a supported SC3 unit."""
    return _SC3_SENSOR_DEVICE_CLASSES.get(unit)


def _sc3_solar_sensor(
    name: str,
    address: int,
    unit: str | None = None,
    multiplier: float = 1,
    precision: int = 0,
    data_processing: int = 0,
    device_class: str | None = None,
) -> ModbusFieldConfig:
    """Create a disabled SC3-only diagnostic sensor for a solar register."""
    return ModbusFieldConfig(
        name=name,
        address=address,
        unit=unit,
        device_class=device_class or _sc3_sensor_device_class(unit),
        state_class=None,
        multiplier=multiplier,
        register=2,
        entity_category="diagnostic",
        enabled_by_default=False,
        conf_option=3,
        supported_version=1,
        poll_rate=1,
        data_processing=data_processing,
        suggested_precision=precision,
        required_products=SOLVIS_SOLAR_PRODUCTS,
    )


REGISTERS.extend(
    _sc3_solar_sensor(*field)
    for field in (
        ("solar_switch_value", 1280),
        ("solar_collector_max_temp", 1281, "°C", 1, 0, 0, "temperature"),
        ("solar_collector_max_hysteresis", 1282, "K"),
        ("solar_reference_hysteresis", 1283, "K"),
        ("solar_limit_hysteresis", 1284, "K"),
        ("solar_tube_start_window_1", 1285, None, 1, 0, 5),
        ("solar_tube_stop_window_1", 1286, None, 1, 0, 5),
        ("solar_tube_runtime", 1287, "s"),
        ("solar_tube_start_interval", 1288, "min"),
        ("solar_tube_interval_factor", 1289, None, 0.1, 1),
        ("solar_antifreeze_fraction", 1290, "%"),
        ("solar_heat_meter_pulses_per_liter", 1291, "pulse/L"),
        ("solar_collector_2_shutdown_delta", 1292, "K"),
        ("solar_collector_2_shutdown_hysteresis", 1293, "K"),
        ("solar_surplus_activation_temp", 1294, "°C", 1, 0, 0, "temperature"),
        ("solar_surplus_heating_circuits_mask", 1295),
        ("solar_tube_start_window_2", 1296, None, 1, 0, 5),
        ("solar_tube_stop_window_2", 1297, None, 1, 0, 5),
        ("solar_parameter_1298_unidentified", 1298),
        ("solar_surplus_shutdown_sensor", 1299),
        ("solar_surplus_shutdown_delta", 1300, "K"),
        ("solar_delta_t_period", 1301, "min"),
        ("solar_delta_t_sensor_s8_s3", 1302, "K"),
        ("solar_reference_max_temp", 1303, "°C", 1, 0, 0, "temperature"),
        ("solar_limit_temp", 1304, "°C", 1, 0, 0, "temperature"),
        ("solar_pressure_min", 1305, "bar", 0.1, 1, 0, "pressure"),
        ("solar_pressure_min_calibration_point", 1306, "bar", 0.1, 1, 0, "pressure"),
        ("solar_pressure_min_voltage", 1307, "V", 0.1, 1, 0, "voltage"),
        ("solar_pressure_max_calibration_point", 1308, "bar", 0.1, 1, 0, "pressure"),
        ("solar_pressure_max_voltage", 1309, "V", 0.1, 1, 0, "voltage"),
        ("solar_tube_post_stagnation_flush", 1310, "min"),
        ("solar_secondary_start_delta_t_1", 1536, "K"),
        ("solar_secondary_start_delta_t_2", 1537, "K"),
        ("solar_secondary_heating_hysteresis", 1538, "K"),
        ("solar_secondary_hot_water_hysteresis", 1539, "K"),
        ("solar_secondary_target_delta_t", 1540, "K"),
        ("solar_secondary_mode", 1541),
        ("solar_secondary_regulator_p", 1544, None, 0.01, 2),
        ("solar_secondary_regulator_i", 1545, None, 0.001, 3),
        ("solar_secondary_regulator_d", 1546, None, 0.01, 2),
        ("solar_secondary_max_startup_time", 1547, "s"),
        ("solar_secondary_min_shutdown_criteria_time", 1548, "s"),
        ("solar_primary_start_delta_t_1", 1792, "K"),
        ("solar_primary_start_delta_t_2", 1793, "K"),
        ("solar_primary_min_pump_runtime", 1794),
        ("solar_primary_absolute_temp", 1795, "K", 1, 0, 0, "temperature"),
        ("solar_primary_target_delta_t", 1796, "K"),
        ("solar_primary_mode", 1797),
        ("solar_primary_regulator_p", 1800, None, 0.01, 2),
        ("solar_primary_regulator_i", 1801, None, 0.001, 3),
        ("solar_primary_regulator_d", 1802, None, 0.01, 2),
        ("solar_primary_max_startup_time", 1803, "s"),
        ("solar_primary_min_shutdown_criteria_time", 1804, "s"),
    )
)


def _sc3_warm_water_sensor(
    name: str,
    address: int,
    unit: str | None = None,
    multiplier: float = 1,
    precision: int = 0,
    required_products: tuple[str, ...] = (),
    conf_option: int = 0,
) -> ModbusFieldConfig:
    """Create a disabled SC3-only diagnostic sensor for a warm-water register."""
    return ModbusFieldConfig(
        name=name,
        address=address,
        unit=unit,
        device_class=_sc3_sensor_device_class(unit),
        state_class=None,
        multiplier=multiplier,
        register=2,
        entity_category="diagnostic",
        enabled_by_default=False,
        conf_option=conf_option,
        supported_version=1,
        poll_rate=1,
        suggested_precision=precision,
        required_products=required_products,
    )


def _sc3_hkr_sensor(
    name: str,
    address: int,
    conf_option: int,
    unit: str | None = None,
    multiplier: float = 1,
    precision: int = 0,
    input_type: int = 0,
    raw_unsigned: bool = False,
) -> ModbusFieldConfig:
    """Create a disabled SC3-only diagnostic entity for a heating circuit."""
    return ModbusFieldConfig(
        name=name,
        address=address,
        unit=unit,
        device_class=_sc3_sensor_device_class(unit),
        state_class=None,
        multiplier=multiplier,
        register=2,
        entity_category="diagnostic",
        enabled_by_default=False,
        conf_option=conf_option,
        supported_version=1,
        poll_rate=1,
        input_type=input_type,
        raw_unsigned=raw_unsigned,
        suggested_precision=precision,
    )


_SC3_HKR_SENSOR_FIELDS = (
    (0, "status_raw", None, 1, 0, 0, True),
    (11, "room_influence", "%", 1, 0, 0, False),
    (12, "start_overshoot", "%", 1, 0, 0, False),
    (13, "preheat_time", "min", 1, 0, 0, False),
    (14, "flow_temp_max", "°C", 1, 0, 0, False),
    (15, "flow_temp_min", "°C", 1, 0, 0, False),
    (16, "offset", "K", 1, 0, 0, False),
    (17, "offset_correction", "K", 1, 0, 0, False),
    (18, "averaging_period", "min", 1, 0, 0, False),
    (19, "room_temp_shutoff_enabled", None, 1, 0, 4, False),
    (20, "room_temp_shutoff_hysteresis", "K", 1, 0, 0, False),
    (21, "outdoor_temp_max_shutoff_enabled", None, 1, 0, 4, False),
    (22, "outdoor_temp_max", "°C", 1, 0, 0, False),
    (23, "outdoor_temp_max_shutoff_hysteresis", "K", 1, 0, 0, False),
    (24, "outdoor_temp_min_shutoff_enabled", None, 1, 0, 4, False),
    (25, "outdoor_temp_min", "°C", 1, 0, 0, False),
    (26, "outdoor_temp_min_shutoff_hysteresis", "K", 1, 0, 0, False),
    (27, "frost_outdoor_temp", "°C", 1, 0, 0, False),
    (28, "frost_room_temp", "°C", 1, 0, 0, False),
    (29, "mixer_total_runtime", "s", 1, 0, 0, False),
    (30, "mixer_cycle_time", "s", 1, 0, 0, False),
    (31, "mixer_runtime_factor", "s/K", 0.1, 1, 0, False),
    (32, "day_temp_time_limit", "°C", 1, 0, 0, False),
    (33, "day_duration_time_limit", "h", 1, 0, 0, False),
    (34, "setback_temp_time_limit", "°C", 1, 0, 0, False),
    (35, "setback_duration_time_limit", "h", 1, 0, 0, False),
    (44, "mixer_start_phase", "s", 1, 0, 0, False),
)

for _circuit, _base_address, _conf_option in (
    ("hkr1", 2816, 0),
    ("hkr2", 3072, 1),
    ("hkr3", 3328, 2),
):
    REGISTERS.extend(
        _sc3_hkr_sensor(
            name=f"{_circuit}_{_suffix}",
            address=_base_address + _offset,
            conf_option=_conf_option,
            unit=_unit,
            multiplier=_multiplier,
            precision=_precision,
            input_type=_input_type,
            raw_unsigned=_raw_unsigned,
        )
        for _offset, _suffix, _unit, _multiplier, _precision, _input_type, _raw_unsigned in _SC3_HKR_SENSOR_FIELDS
    )


REGISTERS.extend(
    _sc3_warm_water_sensor(*field)
    for field in (
        ("warm_water_mode_raw", 2304),
        ("warm_water_start_delta", 2306, "K", 0.1, 1),
        ("warm_water_delta_response_time", 2307, "s"),
        ("warm_water_stop_delta", 2308, "K"),
        ("warm_water_min_start_time", 2309, "s"),
        ("warm_water_start_limit_delta", 2310, "K", 0.1, 1),
        ("warm_water_pump_smoothing", 2311),
        ("warm_water_min_runtime", 2312, "s"),
        ("warm_water_buffer_min_temp", 2313, "°C"),
        ("warm_water_reheat_lockout_time", 2315, "min"),
        ("warm_water_reheat_min_runtime", 2316, "s"),
        ("warm_water_reheat_stop_delta", 2317, "K"),
        ("warm_water_reheat_burner_output", 2318, "%", 1, 0, ("solvis_gas_burner", "solvis_oil_burner")),
        ("warm_water_buffer_start_delta_burner", 2319, "K", 1, 0, ("solvis_gas_burner", "solvis_oil_burner")),
        ("warm_water_buffer_stop_delta_burner", 2320, "K", 1, 0, ("solvis_gas_burner", "solvis_oil_burner")),
        ("warm_water_mixing_min_temp", 2321, "°C"),
        ("warm_water_flow_min_wss36", 2323, "L/min", 0.1, 1),
        ("warm_water_flow_mid_wss36", 2324, "L/min", 0.1, 1),
        ("warm_water_flow_max_wss36", 2325, "L/min", 0.1, 1),
        ("warm_water_station_selection", 2326),
        ("warm_water_regulator_i1_output", 2327),
        ("warm_water_regulator_i1_time", 2328),
        ("warm_water_regulator_i1_correction_limit", 2329),
        ("warm_water_regulator_i2", 2330, None, 0.1, 1),
        ("warm_water_regulator_i2_output", 2331),
        ("warm_water_regulator_i2_time", 2332),
        ("warm_water_regulator_i2_correction_limit", 2333),
        ("warm_water_regulator_i3", 2334, None, 0.1, 1),
        ("warm_water_regulator_i3_output", 2335),
        ("warm_water_regulator_i3_time", 2336),
        ("warm_water_regulator_i3_correction_limit", 2337),
        ("warm_water_regulator_start_damping", 2338),
        ("warm_water_regulator_d", 2339),
        ("warm_water_regulator_d_time", 2340),
        ("warm_water_regulator_d_influence", 2341),
        ("warm_water_regulator_d_correction_duration", 2342),
        ("warm_water_regulator_d_i_correction_flow_increase", 2343),
        ("warm_water_regulator_d_i_correction_flow_decrease", 2344),
        ("warm_water_regulator_d_correction_negative", 2345),
        ("warm_water_regulator_d_correction_positive", 2346),
        ("warm_water_regulator_negative_intervention_delta", 2347, "K", 0.1, 1),
        ("warm_water_regulator_negative_d_correction_limit", 2348, "%"),
        ("warm_water_regulator_positive_intervention_delta", 2349, "K", 0.1, 1),
        ("warm_water_regulator_positive_d_correction_limit", 2350, "%"),
        ("warm_water_regulator_gain", 2351, "%"),
        ("warm_water_regulator_p", 2352, None, 0.1, 1),
        ("warm_water_regulator_p_dynamic", 2353, "%"),
        ("warm_water_regulator_p_time", 2354, "s", 0.5, 1),
        ("warm_water_regulator_i", 2355, None, 0.1, 1),
        ("warm_water_regulator_i_time", 2356, "s", 0.5, 1),
        ("warm_water_regulator_d_flow_correction_limit", 2357),
        ("warm_water_regulator_i_correction_max", 2358),
        ("warm_water_output_min_wss24", 2359, "%", 0.25, 2),
        ("warm_water_flow_min_wss24", 2360, "L/min", 0.1, 1),
        ("warm_water_output_mid_wss24", 2361, "%", 0.25, 2),
        ("warm_water_flow_mid_wss24", 2362, "L/min", 0.1, 1),
        ("warm_water_output_max_wss24", 2363, "%", 0.25, 2),
        ("warm_water_flow_max_wss24", 2364, "L/min", 0.1, 1),
        ("warm_water_flow_regulator_i_dynamic_1", 2365, "%"),
        ("warm_water_flow_regulator_i_dynamic_2", 2366, "%"),
        ("warm_water_flow_regulator_i_max_adjustment", 2367),
        ("warm_water_flow_regulator_curve_correction_disabled", 2368),
        ("warm_water_flow_regulator_5k_correction", 2369, "K", 0.1, 1),
        ("warm_water_flow_regulator_postrun", 2370, "s", 0.5, 1),
        ("warm_water_pulses_per_liter", 2371, "pulse/L"),
        ("warm_water_flow_regulator_shutdown_temp", 2372, "°C"),
        ("warm_water_flow_regulator_gain", 2373, "%"),
        ("warm_water_flow_regulator_i_dynamic_reduction", 2374, "%"),
        ("warm_water_flow_regulator_d_increase", 2375, None, 0.1, 1),
        ("warm_water_flow_regulator_d_decrease", 2376, None, 0.1, 1),
        ("warm_water_flow_regulator_d_time", 2377, "s", 0.5, 1),
        ("warm_water_flow_curve_wss24", 2378, "%", 0.5, 1),
        ("warm_water_flow_curve_wss36", 2379, "%", 0.5, 1),
        ("warm_water_output_min_wss36", 2380, "%", 0.25, 2),
        ("warm_water_output_mid_wss36", 2381, "%", 0.25, 2),
        ("warm_water_output_max_wss36", 2382, "%", 0.25, 2),
        ("warm_water_lino3_setpoint_mode", 2383, None, 1, 0, ("solvis_lino",)),
        ("warm_water_cycling_limit", 2384, "%"),
        ("warm_water_shutoff_time_raw", 2385),
        ("warm_water_cycle_time_raw", 2386),
        ("warm_water_comfort_reheat_zone_3_over_s4", 2387),
        ("warm_water_reheat_frost_protection_start_temp", 2388, "°C"),
        ("warm_water_mia_meter_pulses_per_liter", 2389, "pulse/L", 1, 0, ("solvis_mia",), 4),
        ("warm_water_reheat_heatpump_output_percent", 2390, "%", 1, 0, SOLVIS_HEATPUMP_PRODUCTS, 4),
        ("warm_water_reheat_heatpump_output_absolute", 2391, "kW", 0.1, 1, SOLVIS_HEATPUMP_PRODUCTS, 4),
    )
)


def _sc3_component_sensor(
    name: str,
    address: int,
    unit: str | None = None,
    multiplier: float = 1,
    precision: int = 0,
    raw_unsigned: bool = False,
    conf_option: int = 0,
    required_products: tuple[str, ...] = (),
    required_product_groups: tuple[tuple[str, ...], ...] = (),
) -> ModbusFieldConfig:
    """Create a disabled SC3 diagnostic sensor for a tagged component register."""
    return ModbusFieldConfig(
        name=name,
        address=address,
        unit=unit,
        device_class=_sc3_sensor_device_class(unit),
        state_class=None,
        multiplier=multiplier,
        register=2 if address < 32768 else 1,
        entity_category="diagnostic",
        enabled_by_default=False,
        conf_option=conf_option,
        supported_version=1,
        poll_rate=1,
        raw_unsigned=raw_unsigned,
        suggested_precision=max(precision, 2 if multiplier == 0.01 else 0),
        required_products=required_products,
        required_product_groups=required_product_groups,
    )


_SC3_HEATPUMP_SENSOR_FIELDS = (
    ("sc3_seconds_logging_selection", 6),
    ("solvis_lea_modbus_rtu_address", 19),
    ("solvis_lea_modbus_parity", 20),
    ("solvis_lea_modbus_baud_rate", 21),
    ("solvis_lea_console_logging", 26),
    ("solvis_lea_hot_water_charging_pump_offset", 810, "K"),
    ("solvis_lea_charging_pump_afterrun", 811, "s"),
    ("solvis_lea_max_return_temperature", 816, "°C"),
    ("solvis_lea_hot_water_support_after", 817, "min"),
    ("solvis_lea_heating_support_after", 818, "min"),
    ("solvis_lea_compressor_idle_time", 826, "s"),
    ("solvis_lea_minimum_heatpump_output", 827, "kW"),
    ("solvis_lea_hot_water_heatpump_output", 829, "kW"),
    ("solvis_lea_heatpump_frost_protection_temperature", 830, "°C"),
    ("solvis_lea_frost_protection_outdoor_temperature", 831, "°C"),
    ("solvis_lea_heating_charging_pump_offset", 832, "K"),
    ("solvis_lea_silent_mode", 834),
    ("solvis_lea_hot_water_buffer_start_delta", 840, "K"),
    ("solvis_lea_hot_water_buffer_stop_delta", 841, "K"),
    ("solvis_lea_heating_buffer_start_delta", 842, "K"),
    ("solvis_lea_heating_buffer_stop_delta", 843, "K"),
    ("solvis_lea_flags_raw", 844),
    ("solvis_lea_silent_compressor_speed", 845, "%"),
    ("solvis_lea_heating_pump_regulator_p", 846, None, 0.01),
    ("solvis_lea_heating_pump_regulator_i", 847, None, 0.001, 3),
    ("solvis_lea_heating_pump_regulator_d", 848, None, 0.01),
    ("solvis_lea_charging_pump_flow_min", 850, "L/min", 0.1, 1),
    ("solvis_lea_charging_pump_flow_max", 854, "L/min", 0.1, 1),
    ("solvis_lea_heating_start_flow", 855, "L/min", 0.1, 1),
    ("solvis_lea_heating_flow_override_max", 856, "L/min", 0.1, 1),
    ("solvis_lea_heating_temperature_override_max", 857, "K", 0.1, 1),
    ("solvis_lea_heating_pump_controller_p", 870, None, 0.01),
    ("solvis_lea_heating_pump_controller_i", 871, None, 0.001, 3),
    ("solvis_lea_heating_pump_controller_d", 872, None, 0.01),
    ("solvis_lea_specific_power_offset", 876, "kW", 0.1, 1),
    ("solvis_lea_temperature_undercoverage", 877, "K", 0.1, 1),
    ("solvis_lea_electric_heating_efficiency", 878, "%", 0.1, 1),
    ("solvis_lea_electric_heater_power_1", 879, "kW", 0.1, 1),
    ("solvis_lea_electric_heater_power_2", 880, "kW", 0.1, 1),
    ("solvis_lea_electric_heater_power_1_eco", 881, "kW", 0.1, 1),
    ("solvis_lea_electric_heater_power_2_eco", 882, "kW", 0.1, 1),
    ("solvis_lea_8kw_bivalence_max_temperature", 883, "°C"),
    ("solvis_lea_11_14kw_bivalence_max_temperature", 884, "°C"),
    ("solvis_lea_heating_circuit_step_period_raw", 885),
    ("solvis_lea_heating_circuit_flow_factor_raw", 886),
    ("solvis_lea_heating_circuit_flow_change_per_step", 887, "L/min", 0.1, 1),
    ("solvis_lea_heating_target_offset_raw", 888),
    ("solvis_lea_type_backup_raw", 889, None, 1, 0, True),
    ("heatpump_cooling_hkr1_mixer_total_runtime", 906, "s"),
    ("heatpump_cooling_hkr1_mixer_cycle_time", 907, "s"),
    ("heatpump_cooling_hkr1_mixer_runtime_factor", 908),
    ("heatpump_cooling_charging_pump_flow_min", 909, "L/min", 0.1, 1),
    ("heatpump_cooling_charging_pump_flow_max", 910, "L/min", 0.1, 1),
    ("heatpump_cooling_charging_pump_pwm_min", 911, "L/min", 0.1, 1),
    ("heatpump_cooling_charging_pump_pwm_max", 912, "L/min", 0.1, 1),
    ("solvis_mia_defrost_interval", 913, "min"),
    ("solvis_mia_defrost_end_condensing_temperature", 914, "°C", 0.01, 2),
    ("solvis_mia_defrost_relative_delta_threshold", 915, "K", 0.01, 2),
    ("solvis_mia_defrost_absolute_delta_threshold", 916, "K", 0.01, 2),
    ("solvis_mia_max_compressor_speed_during_defrost", 917, "rpm"),
    ("solvis_mia_min_compressor_speed_during_defrost", 918, "rpm"),
    ("solvis_mia_evaporator_property_index_low_raw", 919, None, 1, 0, True),
    ("solvis_mia_evaporator_property_index_high_raw", 920, None, 1, 0, True),
    ("solvis_mia_temperature_threshold_for_standby", 921, "°C", 0.1, 1),
    ("solvis_mia_max_compressor_speed_heating_cooling", 922, "rpm"),
    ("solvis_mia_compressor_stop_delay_after_defrost", 923, "s"),
    ("solvis_mia_four_way_switching_speed", 924, "rpm"),
    ("solvis_mia_four_way_switching_delta_pressure", 925, "bar", 0.01, 2),
    ("solvis_mia_defrost_flow_rate", 926, "L/min", 0.1, 1),
    ("solvis_mia_defrost_slowdown_condensing_temperature", 927, "°C", 0.01, 2),
    ("solvis_mia_defrost_slowdown_speed", 928, "rpm"),
    ("solvis_mia_fan_silent_speed_heating_ziehl_abegg", 929, "%"),
    ("solvis_mia_fan_speed_1_heating_ziehl_abegg", 930, "%"),
    ("solvis_mia_fan_speed_2_slow_heating_ziehl_abegg", 931, "%"),
    ("solvis_mia_fan_speed_2_fast_heating_ziehl_abegg", 932, "%"),
    ("solvis_mia_fan_silent_speed_heating_weiguang", 933, "%"),
    ("solvis_mia_fan_speed_1_heating_weiguang", 934, "%"),
    ("solvis_mia_fan_speed_2_slow_heating_weiguang", 935, "%"),
    ("solvis_mia_fan_speed_2_fast_heating_weiguang", 936, "%"),
    ("solvis_mia_fan_oem", 937),
    ("solvis_mia_fan_silent_speed_cooling_ziehl_abegg", 938, "%"),
    ("solvis_mia_fan_speed_1_cooling_ziehl_abegg", 939, "%"),
    ("solvis_mia_fan_speed_2_slow_cooling_ziehl_abegg", 940, "%"),
    ("solvis_mia_fan_speed_2_fast_cooling_ziehl_abegg", 941, "%"),
    ("solvis_mia_fan_silent_speed_cooling_weiguang", 942, "%"),
    ("solvis_mia_fan_speed_1_cooling_weiguang", 943, "%"),
    ("solvis_mia_fan_speed_2_slow_cooling_weiguang", 944, "%"),
    ("solvis_mia_fan_speed_2_fast_cooling_weiguang", 945, "%"),
    ("solvis_mia_defrost_relay_lengthening", 947, "min"),
    ("heatpump_defrost_flow_source_fixed", 948),
    ("heatpump_regulation_spread_p", 957, None, 0.01),
    ("heatpump_regulation_spread_i", 958, None, 0.001, 3),
    ("heatpump_regulation_spread_d", 959, None, 0.01),
    ("heatpump_regulation_output_p", 960, None, 0.01),
    ("heatpump_regulation_output_i", 961, None, 0.001, 3),
    ("heatpump_regulation_output_d", 962, None, 0.01),
    ("heatpump_regulation_flow_p", 963, None, 0.01),
    ("heatpump_regulation_flow_i", 964, None, 0.001, 3),
    ("heatpump_regulation_flow_d", 965, None, 0.01),
    ("heatpump_expected_power_ramp_slope", 966, "kW/min", 0.1, 1),
    ("heatpump_setpoint_power_ramp_slope_raw", 967),
    ("heatpump_heating_rod_power_ramp_slope_raw", 968),
    ("heatpump_setpoint_flow_ramp_slope_raw", 969),
    ("heatpump_hot_water_target_spread", 970, "K"),
    ("heatpump_heating_spread_offset_max", 971, "K"),
    ("heatpump_power_setpoint_filter_time", 972, "s"),
    ("heatpump_spread_ramp_slope_raw", 973),
    ("heatpump_flow_temperature_sensor_correction", 974, "K", 0.1, 1),
    ("heatpump_return_temperature_sensor_correction", 975, "K", 0.1, 1),
    ("heatpump_heatloop_integration_factor", 976, "W/(K·s)"),
    ("heatpump_heatloop_max_power_change_rate", 977, "W/s"),
    ("heatpump_heating_rod_modbus_command", 3633),
)

_SC3_BURNER_SENSOR_FIELDS = (
    ("burner_release_during_lockout", 278),
    ("burner_heating_buffer_start_delta", 769, "K"),
    ("burner_heating_buffer_stop_delta", 770, "K"),
    ("burner_heating_minimum_runtime", 771, "s"),
    ("burner_stage_2_start_delta", 779, "K"),
    ("burner_stage_2_stop_delta", 780, "K"),
    ("burner_modulation_minimum_temperature", 781, "°C"),
    ("burner_modulation_minimum_voltage", 782, "V", 0.1, 1),
    ("burner_modulation_maximum_temperature", 783, "°C"),
    ("burner_modulation_maximum_voltage", 784, "V", 0.1, 1),
    ("burner_flue_gas_length_compensation", 788, "%"),
    ("burner_stage_2_enable", 801),
    ("burner_stage_2_delay", 802, "s"),
    ("burner_manual_off", 803),
    ("solid_fuel_boiler_temperature_regulator_p", 1034, "K", 0.01, 2),
    ("solid_fuel_boiler_temperature_regulator_i", 1035, None, 0.001, 3),
    ("solid_fuel_boiler_temperature_regulator_d", 1036, None, 0.01),
    ("solid_fuel_boiler_minimum_temperature", 1037, "°C"),
    ("solid_fuel_boiler_hysteresis", 1038, "K"),
    ("solid_fuel_boiler_pump_start_delta", 1039, "K"),
    ("solid_fuel_boiler_pump_stop_delta", 1040, "K"),
)

_SC3_SOLID_FUEL_SENSOR_FIELDS = (
    ("external_heat_request_temperature", 264, "°C"),
    ("external_heat_request_hysteresis", 265, "K"),
    ("foreign_boiler_temperature_regulator_p", 793, None, 0.01),
    ("foreign_boiler_temperature_regulator_i", 794, None, 0.001, 3),
    ("foreign_boiler_temperature_regulator_d", 795, None, 0.01),
    ("foreign_boiler_storage_temperature_regulator_p", 796, None, 0.01),
    ("foreign_boiler_storage_temperature_regulator_i", 797, None, 0.001, 3),
    ("foreign_boiler_storage_temperature_regulator_d", 798, None, 0.01),
    ("lino_charging_pump_regulation_time", 833, "s"),
    ("lino_or_foreign_boiler_minimum_temperature", 1041, "°C"),
    ("lino_or_foreign_boiler_hysteresis", 1042, "K"),
    ("lino_or_foreign_boiler_pump_start_delta", 1043, "K"),
    ("lino_or_foreign_boiler_pump_stop_delta", 1044, "K"),
    ("external_heat_request_analog_input", 33042, "mV"),
)


def _sc3_component_required_products(name: str) -> tuple[str, ...]:
    """Return product choices that make a tagged component register relevant."""
    if name.startswith("solvis_mia_"):
        return ("solvis_mia",)
    if name.startswith("solvis_lea_"):
        return ("solvis_lea_pro",)
    if name.startswith(("heatpump_",)):
        return SOLVIS_HEATPUMP_PRODUCTS
    if name.startswith("burner_"):
        return SOLVIS_BURNER_PRODUCTS
    if name.startswith("solid_fuel_boiler_"):
        return (*SOLVIS_SOLID_FUEL_PRODUCTS, *SOLVIS_BURNER_PRODUCTS)
    if name == "lino_charging_pump_regulation_time":
        return ("solvis_lino",)
    if name.startswith(("foreign_boiler_", "lino_or_foreign_boiler_")):
        return (*SOLVIS_SOLID_FUEL_PRODUCTS, *SOLVIS_BURNER_PRODUCTS)
    if name.startswith("external_heat_request_"):
        return SOLVIS_SECONDARY_HEAT_SOURCE_PRODUCTS
    return ()


def _sc3_component_required_product_groups(name: str) -> tuple[tuple[str, ...], ...]:
    """Return product groups that must all be represented for a register."""
    if name.startswith("heatpump_hybrid_"):
        return (SOLVIS_HEATPUMP_PRODUCTS, SOLVIS_BURNER_PRODUCTS)
    return ()


for _field in _SC3_HEATPUMP_SENSOR_FIELDS:
    REGISTERS.append(
        _sc3_component_sensor(
            *_field,
            conf_option=4,
            required_products=_sc3_component_required_products(_field[0]),
            required_product_groups=_sc3_component_required_product_groups(_field[0]),
        )
    )

for _field in _SC3_BURNER_SENSOR_FIELDS:
    REGISTERS.append(
        _sc3_component_sensor(
            *_field,
            required_products=_sc3_component_required_products(_field[0]),
        )
    )

for _field in _SC3_SOLID_FUEL_SENSOR_FIELDS:
    REGISTERS.append(
        _sc3_component_sensor(
            *_field,
            required_products=_sc3_component_required_products(_field[0]),
        )
    )

SC3_TAGGED_SENSOR_NAMES = frozenset(
    field[0]
    for fields in (
        _SC3_HEATPUMP_SENSOR_FIELDS,
        _SC3_BURNER_SENSOR_FIELDS,
        _SC3_SOLID_FUEL_SENSOR_FIELDS,
    )
    for field in fields
)


_SC3_RAW_REGISTER_RANGES = (
    (3, 8),
    (10, 14),
    (19, 26),
    (28, 33),
    (256, 270),
    (272, 325),
    (512, 513),
    (768, 786),
    (788, 811),
    (816, 818),
    (826, 827),
    (829, 834),
    (840, 848),
    (850, 850),
    (854, 857),
    (870, 872),
    (876, 889),
    (891, 950),
    (952, 988),
    (1032, 1044),
    (1280, 1310),
    (1536, 1541),
    (1544, 1548),
    (1792, 1797),
    (1800, 1804),
    (2048, 2048),
    (2050, 2054),
    (2560, 2567),
    (3584, 3633),
    (3841, 3844),
    (3846, 3849),
    (3851, 3854),
    (3856, 3859),
    (3861, 3864),
    (3866, 3870),
    (4096, 4116),
    (4352, 4545),
    (33542, 33542),
    (33551, 33551),
    (33554, 33556),
    (34560, 34567),
)


def _sc3_raw_register_required_products(address: int) -> tuple[str, ...]:
    """Return product dependencies for still-unnamed component registers."""
    if 768 <= address <= 786 or 788 <= address <= 809:
        return SOLVIS_BURNER_PRODUCTS
    if 810 <= address <= 889 or 891 <= address <= 950 or 952 <= address <= 988:
        return SOLVIS_HEATPUMP_PRODUCTS
    if 1032 <= address <= 1044:
        return (*SOLVIS_SOLID_FUEL_PRODUCTS, *SOLVIS_BURNER_PRODUCTS)
    if (
        1280 <= address <= 1310
        or 1536 <= address <= 1548
        or 1792 <= address <= 1804
    ):
        return SOLVIS_SOLAR_PRODUCTS
    if 3841 <= address <= 3844:
        return SOLVIS_BURNER_PRODUCTS
    if 3846 <= address <= 3849 or 3851 <= address <= 3854:
        return SOLVIS_SOLAR_PRODUCTS
    if 3856 <= address <= 3859:
        return SOLVIS_HEATPUMP_PRODUCTS
    return ()


_SC3_CONFIGURED_ADDRESSES = {register.address for register in REGISTERS}

REGISTERS.extend(
    ModbusFieldConfig(
        name=f"sc3_register_{_address}",
        address=_address,
        unit=None,
        device_class=None,
        state_class=None,
        multiplier=1,
        register=2 if _address < 32768 else 1,
        entity_category="diagnostic",
        enabled_by_default=False,
        supported_version=1,
        poll_rate=1,
        raw_unsigned=True,
        suggested_precision=0,
        required_products=_sc3_raw_register_required_products(_address),
    )
    for _start, _end in _SC3_RAW_REGISTER_RANGES
    for _address in range(_start, _end + 1)
    if _address not in _SC3_CONFIGURED_ADDRESSES
)

DERIVATIVE_SENSORS: dict[str, dict] = {
    "stored_energy_12": {
        "source_keys": ["warm_water_buffer_temp_s1", "heating_buffer_upper_temp_s4", "heating_buffer_lower_temp_s9", "storage_reference_temp_s3"],
        "unit": "kWh",
        "device_class": "energy",
        "state_class": None,
        "entity_category": None,
        "suggested_display_precision": 0,
        "compute_mode": "stored_energy_12",
    },
    "burner_power_thermal": {
        "source_keys": ["burner_modulation_o1"],
        "unit": "kW",
        "device_class": "power",
        "state_class": SensorStateClass.MEASUREMENT,
        "entity_category": None,
        "suggested_display_precision": 1,
        "compute_mode": "burner_power_thermal",
        "required_config_key": CONF_BURNER_POWER_THERMAL_MAX,
        "required_products": SOLVIS_BURNER_PRODUCTS,
    },
}

STORAGE_TYPE_CONFIG: dict[str, dict] = {
    "SolvisLeo 180": {
        "volumes": [100, 80, 0],
    },
    "SolvisBen Solo": {
        "volumes": [133, 56, 51],
    },
    "SolvisBen WP": {
        "volumes": [133, 48, 51],
    },
    "SolvisBen Hybrid": {
        "volumes": [133, 45, 51],
    },
    "SolvisMax 457 Solo/WP": {
        "volumes": [96, 22, 330],
    },
    "SolvisMax 457 Hybrid": {
        "volumes": [96, 22, 330],
    },
    "SolvisMax 757 Solo/WP": {
        "volumes": [171, 34, 478],
    },
    "SolvisMax 757 Hybrid": {
        "volumes": [171, 34, 478],
    },
    "SolvisMax 957 Solo/WP (82/34/796)": {
        "volumes": [82, 34, 762],
    },
    "SolvisMax 957 Solo/WP (212/34/663)": {
        "volumes": [212, 34, 629],
    },
    "SolvisMax 957 Solo/WP (301/34/574)": {
        "volumes": [301, 34, 540],
    },
    "SolvisMax 957 Hybrid (82/34/796)": {
        "volumes": [82, 34, 762],
    },
    "SolvisMax 957 Hybrid (212/34/663)": {
        "volumes": [212, 34, 629],
    },
    "SolvisMax 957 Hybrid (301/34/574)": {
        "volumes": [301, 34, 540],
    },
}
