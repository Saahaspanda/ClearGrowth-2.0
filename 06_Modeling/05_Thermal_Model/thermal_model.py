
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CLEARGROWTH 2.0
# MODEL 4: GREENHOUSE THERMAL MODEL
#
# Estimates:
# 1. Hourly indoor greenhouse temperature
# 2. Hours above the lettuce temperature reference
# 3. Cooling energy required to maintain a temperature target
#
# IMPORTANT:
# This is a preliminary screening model.
# Optical and thermal properties marked as assumptions must
# eventually be replaced with measured or verified values.
# ============================================================

print("\nStarting ClearGrowth Thermal Model...")


# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SOLAR_FILE = (
    PROJECT_ROOT
    / "06_Modeling"
    / "02_Solar_Radiation_Model"
    / "outputs"
    / "solar_radiation_hourly.csv"
)

WEATHER_FILE = (
    PROJECT_ROOT
    / "01_Weather_Data"
    / "hourly_dublin_2016_2025.csv"
)

OUTPUT_FOLDER = Path(__file__).parent / "outputs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. GREENHOUSE GEOMETRY
# ------------------------------------------------------------

WIDTH_M = 6.0
LENGTH_M = 12.0

EAVE_HEIGHT_M = 1.5
RIDGE_HEIGHT_M = 4.5

HALF_WIDTH_M = WIDTH_M / 2
ROOF_RISE_M = RIDGE_HEIGHT_M - EAVE_HEIGHT_M

ROOF_SLOPE_LENGTH_M = np.sqrt(
    HALF_WIDTH_M**2 + ROOF_RISE_M**2
)

NORTH_ROOF_AREA_M2 = (
    ROOF_SLOPE_LENGTH_M * LENGTH_M
)

SOUTH_ROOF_AREA_M2 = (
    ROOF_SLOPE_LENGTH_M * LENGTH_M
)

TOTAL_ROOF_AREA_M2 = (
    NORTH_ROOF_AREA_M2 + SOUTH_ROOF_AREA_M2
)

FLOOR_AREA_M2 = WIDTH_M * LENGTH_M

GREENHOUSE_VOLUME_M3 = (
    (WIDTH_M * EAVE_HEIGHT_M)
    + (0.5 * WIDTH_M * ROOF_RISE_M)
) * LENGTH_M

SIDE_WALL_AREA_M2 = (
    2 * EAVE_HEIGHT_M * LENGTH_M
)

END_WALL_AREA_M2 = (
    2 * (
        WIDTH_M * EAVE_HEIGHT_M
        + 0.5 * WIDTH_M * ROOF_RISE_M
    )
)

TOTAL_ENVELOPE_AREA_M2 = (
    TOTAL_ROOF_AREA_M2
    + SIDE_WALL_AREA_M2
    + END_WALL_AREA_M2
)

print("\nGREENHOUSE GEOMETRY")
print("-------------------")
print("Roof area:", round(TOTAL_ROOF_AREA_M2, 2), "m²")
print("Floor area:", round(FLOOR_AREA_M2, 2), "m²")
print("Volume:", round(GREENHOUSE_VOLUME_M3, 2), "m³")
print(
    "Envelope area:",
    round(TOTAL_ENVELOPE_AREA_M2, 2),
    "m²"
)


# ------------------------------------------------------------
# 3. PANEL SPECIFICATIONS
# ------------------------------------------------------------

PANEL_TYPES = {
    "OPV1": {
        "efficiency": 0.035
    },

    "OPV2": {
        "efficiency": 0.030
    }
}

COVERAGE_LEVELS = [20, 40, 60, 80]

ARRANGEMENTS = [
    "distributed",
    "south_priority"
]


# ------------------------------------------------------------
# 4. THERMAL MODEL ASSUMPTIONS
# ------------------------------------------------------------

# These are provisional modeling assumptions.
# They are NOT verified specifications for the actual
# greenhouse glazing or OPV modules.

# Uncovered roof optical properties.
CLEAR_ROOF_TRANSMITTANCE = 0.75
CLEAR_ROOF_ABSORPTANCE = 0.15
CLEAR_ROOF_REFLECTANCE = 0.10

# Covered OPV roof optical properties.
# These are placeholders because APT is not broadband
# solar transmittance and cannot be used here.

OPV_SOLAR_TRANSMITTANCE = 0.25
OPV_SOLAR_ABSORPTANCE = 0.50
OPV_SOLAR_REFLECTANCE = 0.25

# Fraction of absorbed material heat transferred inward.
CLEAR_ROOF_INWARD_HEAT_FRACTION = 0.50
OPV_INWARD_HEAT_FRACTION = 0.50

# Fraction of transmitted solar radiation that becomes
# heat inside the greenhouse.

INTERIOR_SOLAR_HEAT_RETENTION = 0.90

# Overall heat transfer coefficient of the greenhouse
# envelope. Placeholder; actual cover and wall materials
# must be verified.

U_VALUE_W_M2K = 3.5

# Assumed air exchange rate.
# This is a fixed screening assumption, not a measured
# natural ventilation rate.

VENTILATION_ACH = 10.0

# Air properties.

AIR_DENSITY_KG_M3 = 1.20
AIR_SPECIFIC_HEAT_J_KG_K = 1005.0

# Effective thermal capacity represents the combined
# short-term heat storage of air, structure, soil and contents.
# It is an assumed calibration parameter.

EFFECTIVE_THERMAL_CAPACITY_J_K = 4_000_000

# Lettuce temperature reference.
# 24 C is used as a daytime comparison target, not a
# universal biological limit.

COOLING_SETPOINT_C = 24.0

# Four internal calculation steps per hourly record.

SUBSTEPS_PER_HOUR = 4

SECONDS_PER_HOUR = 3600


# ------------------------------------------------------------
# 5. CHECK OPTICAL ASSUMPTIONS
# ------------------------------------------------------------

for name, values in {
    "Clear roof": (
        CLEAR_ROOF_TRANSMITTANCE,
        CLEAR_ROOF_ABSORPTANCE,
        CLEAR_ROOF_REFLECTANCE
    ),

    "OPV roof": (
        OPV_SOLAR_TRANSMITTANCE,
        OPV_SOLAR_ABSORPTANCE,
        OPV_SOLAR_REFLECTANCE
    )
}.items():

    if not np.isclose(sum(values), 1.0):
        raise ValueError(
            f"{name} optical fractions must sum to 1."
        )


# ------------------------------------------------------------
# 6. LOAD SOLAR DATA
# ------------------------------------------------------------

if not SOLAR_FILE.exists():
    raise FileNotFoundError(
        f"Solar file not found: {SOLAR_FILE}"
    )

solar = pd.read_csv(SOLAR_FILE)

required_solar_columns = [
    "timestamp_utc",
    "north_POA_W_m2",
    "south_POA_W_m2"
]

missing = [
    col for col in required_solar_columns
    if col not in solar.columns
]

if missing:
    raise ValueError(
        f"Missing solar columns: {missing}"
    )

solar["timestamp_utc"] = pd.to_datetime(
    solar["timestamp_utc"],
    utc=True
)

solar = (
    solar
    .sort_values("timestamp_utc")
    .reset_index(drop=True)
)

for col in [
    "north_POA_W_m2",
    "south_POA_W_m2"
]:
    solar[col] = pd.to_numeric(
        solar[col],
        errors="coerce"
    )

if solar[
    ["north_POA_W_m2", "south_POA_W_m2"]
].isna().any().any():

    raise ValueError(
        "Missing solar radiation values."
    )

solar[
    ["north_POA_W_m2", "south_POA_W_m2"]
] = solar[
    ["north_POA_W_m2", "south_POA_W_m2"]
].clip(lower=0)


# ------------------------------------------------------------
# 7. LOAD NASA POWER WEATHER DATA
# ------------------------------------------------------------

if not WEATHER_FILE.exists():
    raise FileNotFoundError(
        f"Weather file not found: {WEATHER_FILE}"
    )

weather_columns = [
    "YEAR",
    "MO",
    "DY",
    "HR",
    "ALLSKY_SFC_SW_DWN",
    "T2M",
    "RH2M",
    "WS2M"
]

weather = pd.read_csv(
    WEATHER_FILE,
    skiprows=14,
    header=None,
    names=weather_columns
)

for col in weather_columns:
    weather[col] = pd.to_numeric(
        weather[col],
        errors="coerce"
    )

# NASA POWER hourly timestamps represent the hour.
# Use the same +30 minute midpoint convention as Model 1.

weather["timestamp_utc"] = (
    pd.to_datetime(
        dict(
            year=weather["YEAR"],
            month=weather["MO"],
            day=weather["DY"]
        ),
        utc=True
    )
    + pd.to_timedelta(weather["HR"], unit="h")
    + pd.Timedelta(minutes=30)
)

weather = weather.replace(-999, np.nan)

weather = weather[
    [
        "timestamp_utc",
        "T2M",
        "RH2M",
        "WS2M"
    ]
].copy()

weather = weather.dropna(
    subset=["timestamp_utc", "T2M", "WS2M"]
)

weather = (
    weather
    .sort_values("timestamp_utc")
    .reset_index(drop=True)
)

if weather["timestamp_utc"].duplicated().any():
    raise ValueError(
        "Duplicate weather timestamps detected."
    )



# ------------------------------------------------------------
# 8. COMBINE SOLAR AND WEATHER DATA
# ------------------------------------------------------------

# First, check whether the two datasets use the same
# timestamp convention. Test offsets in 30-minute steps.

best_offset = None
best_match_count = -1

for minutes in range(-120, 121, 30):

    test_weather = weather.copy()

    test_weather["timestamp_utc"] = (
        test_weather["timestamp_utc"]
        + pd.Timedelta(minutes=minutes)
    )

    matched = solar["timestamp_utc"].isin(
        test_weather["timestamp_utc"]
    ).sum()

    if matched > best_match_count:
        best_match_count = matched
        best_offset = minutes

match_percentage = (
    best_match_count / len(solar) * 100
)

print("\nTIMESTAMP DIAGNOSTICS")
print("---------------------")
print("Solar records:", len(solar))
print("Weather records:", len(weather))
print("Best weather timestamp adjustment:", best_offset, "minutes")
print("Matched solar records:", best_match_count)
print("Match percentage:", round(match_percentage, 3), "%")

# Only accept a timestamp adjustment if at least 99.5%
# of solar records can be matched.

if match_percentage < 99.5:
    raise ValueError(
        "Timestamp matching is below 99.5%. "
        "Check the timestamp diagnostics before continuing."
    )

weather["timestamp_utc"] = (
    weather["timestamp_utc"]
    + pd.Timedelta(minutes=best_offset)
)

data = pd.merge(
    solar,
    weather,
    on="timestamp_utc",
    how="inner",
    validate="one_to_one"
)

data = (
    data
    .sort_values("timestamp_utc")
    .reset_index(drop=True)
)

print("Successfully matched records:", len(data))

data["timestamp_local"] = (
    data["timestamp_utc"]
    .dt.tz_convert("America/Los_Angeles")
)

data["local_date"] = data["timestamp_local"].dt.date
data["local_year"] = data["timestamp_local"].dt.year
data["local_month"] = data["timestamp_local"].dt.month

print("Weather and solar timestamps matched.")


# ------------------------------------------------------------
# 9. CREATE THE 17 CONFIGURATIONS
# ------------------------------------------------------------

scenarios = []

scenarios.append({
    "scenario_id": "Baseline_0pct",
    "technology": "Baseline",
    "coverage_pct": 0,
    "arrangement": "no_panels",
    "north_PV_area_m2": 0.0,
    "south_PV_area_m2": 0.0,
    "efficiency": 0.0
})


for technology, panel in PANEL_TYPES.items():

    efficiency = panel["efficiency"]

    for coverage_pct in COVERAGE_LEVELS:

        total_coverage = coverage_pct / 100

        total_PV_area = (
            TOTAL_ROOF_AREA_M2 * total_coverage
        )

        for arrangement in ARRANGEMENTS:

            if arrangement == "distributed":

                north_PV_area = total_PV_area / 2
                south_PV_area = total_PV_area / 2

            else:

                south_PV_area = min(
                    total_PV_area,
                    SOUTH_ROOF_AREA_M2
                )

                north_PV_area = max(
                    total_PV_area - SOUTH_ROOF_AREA_M2,
                    0
                )

            scenario_id = (
                f"{technology}_"
                f"{coverage_pct}pct_"
                f"{arrangement}"
            )

            scenarios.append({

                "scenario_id": scenario_id,

                "technology": technology,

                "coverage_pct": coverage_pct,

                "arrangement": arrangement,

                "north_PV_area_m2": north_PV_area,

                "south_PV_area_m2": south_PV_area,

                "efficiency": efficiency
            })


print("Configurations created:", len(scenarios))


# ------------------------------------------------------------
# 10. CALCULATE HEAT TRANSFER COEFFICIENTS
# ------------------------------------------------------------

# Envelope conduction.

envelope_heat_loss_W_K = (
    U_VALUE_W_M2K * TOTAL_ENVELOPE_AREA_M2
)

# Ventilation heat exchange.

air_mass_flow_kg_s = (
    AIR_DENSITY_KG_M3
    * GREENHOUSE_VOLUME_M3
    * VENTILATION_ACH
    / 3600
)

ventilation_heat_loss_W_K = (
    air_mass_flow_kg_s
    * AIR_SPECIFIC_HEAT_J_KG_K
)

TOTAL_HEAT_LOSS_COEFFICIENT_W_K = (
    envelope_heat_loss_W_K
    + ventilation_heat_loss_W_K
)

print("\nTHERMAL PARAMETERS")
print("------------------")

print(
    "Envelope heat loss coefficient:",
    round(envelope_heat_loss_W_K, 2),
    "W/K"
)

print(
    "Ventilation heat loss coefficient:",
    round(ventilation_heat_loss_W_K, 2),
    "W/K"
)

print(
    "Total heat loss coefficient:",
    round(TOTAL_HEAT_LOSS_COEFFICIENT_W_K, 2),
    "W/K"
)


# ------------------------------------------------------------
# 11. CALCULATE SOLAR HEAT GAIN FOR EACH SCENARIO
# ------------------------------------------------------------

hourly_results = data[
    [
        "timestamp_utc",
        "timestamp_local",
        "local_date",
        "local_year",
        "local_month",
        "T2M",
        "RH2M",
        "WS2M",
        "north_POA_W_m2",
        "south_POA_W_m2"
    ]
].copy()


for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    north_PV_area = scenario["north_PV_area_m2"]
    south_PV_area = scenario["south_PV_area_m2"]

    north_uncovered_area = (
        NORTH_ROOF_AREA_M2 - north_PV_area
    )

    south_uncovered_area = (
        SOUTH_ROOF_AREA_M2 - south_PV_area
    )

    # Incident solar power on each roof section.

    north_incident_uncovered = (
        data["north_POA_W_m2"]
        * north_uncovered_area
    )

    south_incident_uncovered = (
        data["south_POA_W_m2"]
        * south_uncovered_area
    )

    north_incident_PV = (
        data["north_POA_W_m2"]
        * north_PV_area
    )

    south_incident_PV = (
        data["south_POA_W_m2"]
        * south_PV_area
    )

    # Heat from solar radiation transmitted through
    # the uncovered roof.

    clear_transmitted_heat = (
        north_incident_uncovered
        + south_incident_uncovered
    ) * CLEAR_ROOF_TRANSMITTANCE * (
        INTERIOR_SOLAR_HEAT_RETENTION
    )

    # Heat from solar radiation transmitted through
    # the OPV-covered roof.

    OPV_transmitted_heat = (
        north_incident_PV
        + south_incident_PV
    ) * OPV_SOLAR_TRANSMITTANCE * (
        INTERIOR_SOLAR_HEAT_RETENTION
    )

    # Heat retained by the uncovered roof material.

    clear_absorbed_heat = (
        north_incident_uncovered
        + south_incident_uncovered
    ) * CLEAR_ROOF_ABSORPTANCE * (
        CLEAR_ROOF_INWARD_HEAT_FRACTION
    )

    # OPV absorbs solar energy.
    # A portion is converted into electricity.
    # The remaining absorbed energy is treated as heat.

    total_PV_incident_power = (
        north_incident_PV
        + south_incident_PV
    )

    OPV_absorbed_heat = (
        total_PV_incident_power
        * (
            OPV_SOLAR_ABSORPTANCE
            - scenario["efficiency"]
        )
        * OPV_INWARD_HEAT_FRACTION
    )

    # Total estimated solar heat entering greenhouse.

    total_solar_heat_gain_W = (
        clear_transmitted_heat
        + OPV_transmitted_heat
        + clear_absorbed_heat
        + OPV_absorbed_heat
    )

    hourly_results[
        f"{scenario_id}_solar_heat_gain_W"
    ] = total_solar_heat_gain_W

    hourly_results[
        f"{scenario_id}_solar_heat_gain_kWh"
    ] = (
        total_solar_heat_gain_W / 1000
    )


# ------------------------------------------------------------
# 12. DYNAMIC INDOOR TEMPERATURE SIMULATION
# ------------------------------------------------------------

dt_seconds = (
    SECONDS_PER_HOUR / SUBSTEPS_PER_HOUR
)

thermal_capacity = EFFECTIVE_THERMAL_CAPACITY_J_K

heat_loss_coefficient = (
    TOTAL_HEAT_LOSS_COEFFICIENT_W_K
)

for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    heat_column = (
        f"{scenario_id}_solar_heat_gain_W"
    )

    indoor_temperature = float(
        data["T2M"].iloc[0]
    )

    temperature_results = []
    cooling_results = []

    for row_index, row in enumerate(data.itertuples(index=False)):

        outdoor_temperature = float(row.T2M)

        solar_heat_gain = float(
    hourly_results[heat_column].iloc[row_index]
)

        # Calculate free-running indoor temperature
        # using four smaller steps per hourly interval.

        for _ in range(SUBSTEPS_PER_HOUR):

            heat_loss_W = (
                heat_loss_coefficient
                * (
                    indoor_temperature
                    - outdoor_temperature
                )
            )

            net_heat_W = (
                solar_heat_gain - heat_loss_W
            )

            indoor_temperature += (
                net_heat_W
                * dt_seconds
                / thermal_capacity
            )

        temperature_results.append(
            indoor_temperature
        )

        # Estimate cooling power needed to maintain
        # the selected indoor temperature setpoint.

        heat_loss_at_setpoint_W = (
            heat_loss_coefficient
            * (
                COOLING_SETPOINT_C
                - outdoor_temperature
            )
        )

        cooling_power_W = max(
            solar_heat_gain - heat_loss_at_setpoint_W,
            0
        )

        cooling_results.append(
            cooling_power_W
        )

    hourly_results[
        f"{scenario_id}_indoor_temp_C"
    ] = temperature_results

    hourly_results[
        f"{scenario_id}_cooling_load_W"
    ] = cooling_results

    hourly_results[
        f"{scenario_id}_cooling_energy_kWh"
    ] = (
        np.array(cooling_results)
        / 1000
    )


# ------------------------------------------------------------
# 13. MONTHLY RESULTS
# ------------------------------------------------------------

temperature_columns = [
    col for col in hourly_results.columns
    if col.endswith("_indoor_temp_C")
]

cooling_columns = [
    col for col in hourly_results.columns
    if col.endswith("_cooling_energy_kWh")
]

monthly_temperature = (
    hourly_results
    .groupby(["local_year", "local_month"])[
        temperature_columns
    ]
    .mean()
)

monthly_cooling = (
    hourly_results
    .groupby(["local_year", "local_month"])[
        cooling_columns
    ]
    .sum()
)

monthly = monthly_temperature.join(
    monthly_cooling
)


# ------------------------------------------------------------
# 14. ANNUAL RESULTS
# ------------------------------------------------------------

annual_temperature = (
    hourly_results
    .groupby("local_year")[temperature_columns]
    .mean()
)

annual_cooling = (
    hourly_results
    .groupby("local_year")[cooling_columns]
    .sum()
)

annual = annual_temperature.join(
    annual_cooling
)


# ------------------------------------------------------------
# 15. SCENARIO SUMMARY
# ------------------------------------------------------------

summary_rows = []

for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    temp_column = (
        f"{scenario_id}_indoor_temp_C"
    )

    cooling_column = (
        f"{scenario_id}_cooling_energy_kWh"
    )

    temperature = hourly_results[temp_column]

    cooling_energy = hourly_results[cooling_column]

    summary_rows.append({

        "scenario_id": scenario_id,

        "technology": scenario["technology"],

        "coverage_pct": scenario["coverage_pct"],

        "arrangement": scenario["arrangement"],

        "north_PV_area_m2": (
            scenario["north_PV_area_m2"]
        ),

        "south_PV_area_m2": (
            scenario["south_PV_area_m2"]
        ),

        "mean_indoor_temperature_C": (
            temperature.mean()
        ),

        "maximum_indoor_temperature_C": (
            temperature.max()
        ),

        "hours_above_24C": (
            temperature > COOLING_SETPOINT_C
        ).sum(),

        "hours_above_28C": (
            temperature > 28
        ).sum(),

        "total_cooling_energy_2016_2025_kWh_thermal": (
            cooling_energy.sum()
        ),

        "mean_annual_cooling_kWh_thermal": (
            annual_cooling[
                cooling_column
            ].mean()
        ),

        "maximum_annual_cooling_kWh_thermal": (
            annual_cooling[
                cooling_column
            ].max()
        )
    })


summary = pd.DataFrame(summary_rows)


# ------------------------------------------------------------
# 16. SAVE MODEL ASSUMPTIONS
# ------------------------------------------------------------

assumptions = pd.DataFrame([

    {
        "parameter": "Clear roof solar transmittance",
        "value": CLEAR_ROOF_TRANSMITTANCE,
        "unit": "fraction",
        "status": "Provisional assumption"
    },

    {
        "parameter": "OPV solar transmittance",
        "value": OPV_SOLAR_TRANSMITTANCE,
        "unit": "fraction",
        "status": "Provisional assumption; not APT"
    },

    {
        "parameter": "Clear roof absorptance",
        "value": CLEAR_ROOF_ABSORPTANCE,
        "unit": "fraction",
        "status": "Provisional assumption"
    },

    {
        "parameter": "OPV solar absorptance",
        "value": OPV_SOLAR_ABSORPTANCE,
        "unit": "fraction",
        "status": "Provisional assumption"
    },

    {
        "parameter": "OPV inward heat fraction",
        "value": OPV_INWARD_HEAT_FRACTION,
        "unit": "fraction",
        "status": "Provisional assumption"
    },

    {
        "parameter": "Envelope U-value",
        "value": U_VALUE_W_M2K,
        "unit": "W/m²/K",
        "status": "Provisional assumption"
    },

    {
        "parameter": "Ventilation rate",
        "value": VENTILATION_ACH,
        "unit": "air changes/hour",
        "status": "Fixed screening assumption"
    },

    {
        "parameter": "Effective thermal capacity",
        "value": EFFECTIVE_THERMAL_CAPACITY_J_K,
        "unit": "J/K",
        "status": "Provisional model parameter"
    },

    {
        "parameter": "Cooling setpoint",
        "value": COOLING_SETPOINT_C,
        "unit": "°C",
        "status": "Project comparison target"
    },

    {
        "parameter": "Solar heat retention",
        "value": INTERIOR_SOLAR_HEAT_RETENTION,
        "unit": "fraction",
        "status": "Provisional assumption"
    },

    {
        "parameter": "Calculation steps per hour",
        "value": SUBSTEPS_PER_HOUR,
        "unit": "steps",
        "status": "Numerical calculation setting"
    }
])


# ------------------------------------------------------------
# 17. SAVE OUTPUT FILES
# ------------------------------------------------------------

hourly_results.to_csv(
    OUTPUT_FOLDER / "thermal_hourly.csv",
    index=False
)

monthly.to_csv(
    OUTPUT_FOLDER / "thermal_monthly.csv"
)

annual.to_csv(
    OUTPUT_FOLDER / "thermal_annual.csv"
)

summary.to_csv(
    OUTPUT_FOLDER / "thermal_scenario_summary.csv",
    index=False
)

assumptions.to_csv(
    OUTPUT_FOLDER / "thermal_assumptions.csv",
    index=False
)


# ------------------------------------------------------------
# 18. DISPLAY RESULTS
# ------------------------------------------------------------

print("\n================================================")
print("CLEARGROWTH THERMAL MODEL COMPLETE")
print("================================================")

print("\nScenario comparison:")

display_columns = [
    "scenario_id",
    "mean_indoor_temperature_C",
    "maximum_indoor_temperature_C",
    "hours_above_24C",
    "mean_annual_cooling_kWh_thermal"
]

print(
    summary[display_columns]
    .round(2)
    .to_string(index=False)
)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\nGenerated files:")
print("- thermal_hourly.csv")
print("- thermal_monthly.csv")
print("- thermal_annual.csv")
print("- thermal_scenario_summary.csv")
print("- thermal_assumptions.csv")

print("\nModel execution finished.")
