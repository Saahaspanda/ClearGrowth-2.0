
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CLEARGROWTH 2.0
# MODEL 3: ELECTRICITY GENERATION
# ============================================================

print("\nStarting ClearGrowth Electricity Model...")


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

OUTPUT_FOLDER = Path(__file__).parent / "outputs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. GREENHOUSE GEOMETRY
# ------------------------------------------------------------

GREENHOUSE_WIDTH_M = 6.0
GREENHOUSE_LENGTH_M = 12.0

EAVE_HEIGHT_M = 1.5
RIDGE_HEIGHT_M = 4.5

HALF_WIDTH = GREENHOUSE_WIDTH_M / 2

ROOF_RISE = RIDGE_HEIGHT_M - EAVE_HEIGHT_M

SLOPE_LENGTH_M = np.sqrt(
    HALF_WIDTH**2 + ROOF_RISE**2
)

NORTH_ROOF_AREA_M2 = (
    SLOPE_LENGTH_M * GREENHOUSE_LENGTH_M
)

SOUTH_ROOF_AREA_M2 = (
    SLOPE_LENGTH_M * GREENHOUSE_LENGTH_M
)

TOTAL_ROOF_AREA_M2 = (
    NORTH_ROOF_AREA_M2 + SOUTH_ROOF_AREA_M2
)

FLOOR_AREA_M2 = (
    GREENHOUSE_WIDTH_M * GREENHOUSE_LENGTH_M
)

print("\nGREENHOUSE GEOMETRY")
print("-------------------")

print("North roof:", round(NORTH_ROOF_AREA_M2, 3), "m²")
print("South roof:", round(SOUTH_ROOF_AREA_M2, 3), "m²")
print("Total roof:", round(TOTAL_ROOF_AREA_M2, 3), "m²")
print("Floor area:", round(FLOOR_AREA_M2, 3), "m²")


# ------------------------------------------------------------
# 3. PANEL SPECIFICATIONS
# ------------------------------------------------------------

# PCE = Power Conversion Efficiency.
#
# OPV1 and OPV2 values come from the Phase 2 research.
#
# These are research-device efficiencies, not guaranteed
# commercial module performance.

PANEL_TYPES = {
    "OPV1": {
        "efficiency": 0.035,
        "apt": 0.1649
    },

    "OPV2": {
        "efficiency": 0.030,
        "apt": 0.2294
    }
}

COVERAGE_LEVELS = [20, 40, 60, 80]

ARRANGEMENTS = [
    "distributed",
    "south_priority"
]


# ------------------------------------------------------------
# 4. ELECTRICAL MODEL ASSUMPTIONS
# ------------------------------------------------------------

# We calculate gross DC electricity.
#
# Temperature correction is not applied because the panel
# temperature coefficient still needs verification.
#
# Electrical/system losses are also not applied yet.
#
# Therefore, these results are modeled gross DC estimates,
# not final AC electricity delivered to greenhouse equipment.

TEMPERATURE_FACTOR = 1.0
ELECTRICAL_DERATE = 1.0

# One hourly record represents one hour of energy production.

EXPECTED_INTERVAL_HOURS = 1.0


# ------------------------------------------------------------
# 5. LOAD SOLAR RADIATION DATA
# ------------------------------------------------------------

if not SOLAR_FILE.exists():
    raise FileNotFoundError(
        f"Solar input file not found:\n{SOLAR_FILE}"
    )

solar = pd.read_csv(SOLAR_FILE)

required_columns = [
    "timestamp_utc",
    "north_POA_W_m2",
    "south_POA_W_m2"
]

missing_columns = [
    col for col in required_columns
    if col not in solar.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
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

if solar["timestamp_utc"].duplicated().any():
    raise ValueError("Duplicate timestamps detected.")

for column in [
    "north_POA_W_m2",
    "south_POA_W_m2"
]:
    solar[column] = pd.to_numeric(
        solar[column],
        errors="coerce"
    )

if solar[
    ["north_POA_W_m2", "south_POA_W_m2"]
].isna().any().any():
    raise ValueError("Missing solar radiation values detected.")

solar["north_POA_W_m2"] = (
    solar["north_POA_W_m2"].clip(lower=0)
)

solar["south_POA_W_m2"] = (
    solar["south_POA_W_m2"].clip(lower=0)
)

print("\nSolar records loaded:", len(solar))


# ------------------------------------------------------------
# 6. VALIDATE HOURLY INTERVALS
# ------------------------------------------------------------

time_differences = (
    solar["timestamp_utc"]
    .diff()
    .dropna()
)

if not (
    time_differences
    == pd.Timedelta(hours=1)
).all():

    raise ValueError(
        "Solar data does not contain continuous hourly records. "
        "Check for missing or irregular timestamps."
    )

solar["interval_hours"] = EXPECTED_INTERVAL_HOURS

print("Hourly timestamp validation passed.")


# ------------------------------------------------------------
# 7. CREATE CALIFORNIA LOCAL TIME
# ------------------------------------------------------------

solar["timestamp_local"] = (
    solar["timestamp_utc"]
    .dt.tz_convert("America/Los_Angeles")
)

solar["local_date"] = (
    solar["timestamp_local"].dt.date
)

solar["local_year"] = (
    solar["timestamp_local"].dt.year
)

solar["local_month"] = (
    solar["timestamp_local"].dt.month
)


# ------------------------------------------------------------
# 8. CREATE THE 17 CONFIGURATIONS
# ------------------------------------------------------------

scenarios = []

# Baseline: no photovoltaic panels.

scenarios.append({
    "scenario_id": "Baseline_0pct",
    "technology": "Baseline",
    "coverage_pct": 0,
    "arrangement": "no_panels",
    "north_coverage": 0.0,
    "south_coverage": 0.0,
    "north_PV_area_m2": 0.0,
    "south_PV_area_m2": 0.0,
    "total_PV_area_m2": 0.0,
    "efficiency": 0.0
})


for technology, panel in PANEL_TYPES.items():

    efficiency = panel["efficiency"]

    for coverage_pct in COVERAGE_LEVELS:

        total_coverage = coverage_pct / 100

        # Total PV area is based on total sloped roof area.

        total_PV_area = (
            TOTAL_ROOF_AREA_M2 * total_coverage
        )

        for arrangement in ARRANGEMENTS:

            if arrangement == "distributed":

                # Split PV area equally between both faces.

                north_PV_area = total_PV_area / 2
                south_PV_area = total_PV_area / 2

            elif arrangement == "south_priority":

                # Fill the south-facing roof first.
                # Remaining area goes onto the north roof.

                south_PV_area = min(
                    total_PV_area,
                    SOUTH_ROOF_AREA_M2
                )

                north_PV_area = max(
                    total_PV_area - SOUTH_ROOF_AREA_M2,
                    0
                )

            else:
                raise ValueError("Unknown arrangement.")

            north_coverage = (
                north_PV_area / NORTH_ROOF_AREA_M2
            )

            south_coverage = (
                south_PV_area / SOUTH_ROOF_AREA_M2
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

                "north_coverage": north_coverage,

                "south_coverage": south_coverage,

                "north_PV_area_m2": north_PV_area,

                "south_PV_area_m2": south_PV_area,

                "total_PV_area_m2": total_PV_area,

                "efficiency": efficiency
            })


print("\nNumber of configurations:", len(scenarios))


# ------------------------------------------------------------
# 9. CALCULATE HOURLY ELECTRICITY GENERATION
# ------------------------------------------------------------

hourly_results = solar[
    [
        "timestamp_utc",
        "timestamp_local",
        "local_date",
        "local_year",
        "local_month",
        "north_POA_W_m2",
        "south_POA_W_m2",
        "interval_hours"
    ]
].copy()


for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    efficiency = scenario["efficiency"]

    north_PV_area = scenario["north_PV_area_m2"]

    south_PV_area = scenario["south_PV_area_m2"]

    # --------------------------------------------------------
    # NORTH-FACING PV ELECTRICITY
    # --------------------------------------------------------

    north_DC_kWh = (
        solar["north_POA_W_m2"]
        * north_PV_area
        * efficiency
        * TEMPERATURE_FACTOR
        * ELECTRICAL_DERATE
        * solar["interval_hours"]
        / 1000
    )

    # --------------------------------------------------------
    # SOUTH-FACING PV ELECTRICITY
    # --------------------------------------------------------

    south_DC_kWh = (
        solar["south_POA_W_m2"]
        * south_PV_area
        * efficiency
        * TEMPERATURE_FACTOR
        * ELECTRICAL_DERATE
        * solar["interval_hours"]
        / 1000
    )

    # --------------------------------------------------------
    # TOTAL ELECTRICITY
    # --------------------------------------------------------

    total_DC_kWh = (
        north_DC_kWh + south_DC_kWh
    )

    hourly_results[
        f"{scenario_id}_north_DC_kWh"
    ] = north_DC_kWh

    hourly_results[
        f"{scenario_id}_south_DC_kWh"
    ] = south_DC_kWh

    hourly_results[
        f"{scenario_id}_total_DC_kWh"
    ] = total_DC_kWh

    # Equivalent average DC power during the interval.

    hourly_results[
        f"{scenario_id}_average_DC_kW"
    ] = (
        total_DC_kWh / solar["interval_hours"]
    )


# ------------------------------------------------------------
# 10. CALCULATE MONTHLY GENERATION
# ------------------------------------------------------------

generation_columns = [
    col for col in hourly_results.columns
    if col.endswith("_total_DC_kWh")
]

monthly = (
    hourly_results
    .groupby(["local_year", "local_month"])[
        generation_columns
    ]
    .sum()
)

monthly = monthly.rename(
    columns={
        col: col.replace(
            "_total_DC_kWh",
            "_monthly_DC_kWh"
        )
        for col in generation_columns
    }
)


# ------------------------------------------------------------
# 11. CALCULATE ANNUAL GENERATION
# ------------------------------------------------------------

annual = (
    hourly_results
    .groupby("local_year")[generation_columns]
    .sum()
)

annual = annual.rename(
    columns={
        col: col.replace(
            "_total_DC_kWh",
            "_annual_DC_kWh"
        )
        for col in generation_columns
    }
)


# ------------------------------------------------------------
# 12. CREATE SCENARIO SUMMARY
# ------------------------------------------------------------

summary_rows = []

for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    generation_column = (
        f"{scenario_id}_total_DC_kWh"
    )

    annual_column = (
        f"{scenario_id}_annual_DC_kWh"
    )

    total_generation = (
        hourly_results[generation_column].sum()
    )

    mean_annual_generation = (
        annual[annual_column].mean()
    )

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

        "total_PV_area_m2": (
            scenario["total_PV_area_m2"]
        ),

        "panel_efficiency_pct": (
            scenario["efficiency"] * 100
        ),

        "total_DC_generation_2016_2025_kWh": (
            total_generation
        ),

        "mean_annual_DC_generation_kWh": (
            mean_annual_generation
        ),

        "minimum_annual_DC_generation_kWh": (
            annual[annual_column].min()
        ),

        "maximum_annual_DC_generation_kWh": (
            annual[annual_column].max()
        ),

        "generation_per_PV_area_kWh_m2_year": (
            mean_annual_generation
            / scenario["total_PV_area_m2"]
            if scenario["total_PV_area_m2"] > 0
            else 0
        )
    })


summary = pd.DataFrame(summary_rows)


# ------------------------------------------------------------
# 13. SAVE SCENARIO CONFIGURATIONS
# ------------------------------------------------------------

scenario_table = pd.DataFrame(scenarios)


# ------------------------------------------------------------
# 14. SAVE MODEL ASSUMPTIONS
# ------------------------------------------------------------

assumptions = pd.DataFrame([

    {
        "parameter": "OPV1 efficiency",
        "value": 0.035,
        "unit": "fraction",
        "status": "Phase 2 research-device value"
    },

    {
        "parameter": "OPV2 efficiency",
        "value": 0.030,
        "unit": "fraction",
        "status": "Phase 2 research-device value"
    },

    {
        "parameter": "Temperature factor",
        "value": TEMPERATURE_FACTOR,
        "unit": "factor",
        "status": "No temperature correction applied"
    },

    {
        "parameter": "Electrical derate",
        "value": ELECTRICAL_DERATE,
        "unit": "factor",
        "status": "No system losses applied"
    },

    {
        "parameter": "North roof area",
        "value": NORTH_ROOF_AREA_M2,
        "unit": "m²",
        "status": "Phase 5 geometry"
    },

    {
        "parameter": "South roof area",
        "value": SOUTH_ROOF_AREA_M2,
        "unit": "m²",
        "status": "Phase 5 geometry"
    },

    {
        "parameter": "Total roof area",
        "value": TOTAL_ROOF_AREA_M2,
        "unit": "m²",
        "status": "Phase 5 geometry"
    },

    {
        "parameter": "Greenhouse floor area",
        "value": FLOOR_AREA_M2,
        "unit": "m²",
        "status": "Phase 5 geometry"
    },

    {
        "parameter": "Generation type",
        "value": "Gross DC",
        "unit": "category",
        "status": "Before inverter conversion and system losses"
    },

    {
        "parameter": "Solar input",
        "value": "Hourly plane-of-array irradiance",
        "unit": "W/m²",
        "status": "Model 1 output"
    }

])


# ------------------------------------------------------------
# 15. SAVE OUTPUT FILES
# ------------------------------------------------------------

hourly_results.to_csv(
    OUTPUT_FOLDER / "electricity_hourly.csv",
    index=False
)

monthly.to_csv(
    OUTPUT_FOLDER / "electricity_monthly.csv"
)

annual.to_csv(
    OUTPUT_FOLDER / "electricity_annual.csv"
)

summary.to_csv(
    OUTPUT_FOLDER / "electricity_scenario_summary.csv",
    index=False
)

scenario_table.to_csv(
    OUTPUT_FOLDER / "electricity_scenarios.csv",
    index=False
)

assumptions.to_csv(
    OUTPUT_FOLDER / "electricity_assumptions.csv",
    index=False
)


# ------------------------------------------------------------
# 16. DISPLAY RESULTS
# ------------------------------------------------------------

print("\n================================================")
print("CLEARGROWTH ELECTRICITY MODEL COMPLETE")
print("================================================")

print("\nConfigurations:", len(scenarios))

print("\nAverage annual DC generation:")

display_columns = [
    "scenario_id",
    "total_PV_area_m2",
    "panel_efficiency_pct",
    "mean_annual_DC_generation_kWh"
]

print(
    summary[display_columns]
    .round(3)
    .to_string(index=False)
)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\nGenerated files:")
print("- electricity_hourly.csv")
print("- electricity_monthly.csv")
print("- electricity_annual.csv")
print("- electricity_scenario_summary.csv")
print("- electricity_scenarios.csv")
print("- electricity_assumptions.csv")

print("\nModel execution finished.")
