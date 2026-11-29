
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CLEARGROWTH 2.0
# MODEL 2: CROP LIGHT MODEL
# UPDATED VERSION: CALIFORNIA LOCAL TIME
# ============================================================

print("\nStarting ClearGrowth Crop Light Model...")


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

LOCAL_TIMEZONE = "America/Los_Angeles"


# ------------------------------------------------------------
# 2. GREENHOUSE GEOMETRY
# ------------------------------------------------------------

GREENHOUSE_WIDTH_M = 6
GREENHOUSE_LENGTH_M = 12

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
print("Floor area:", round(FLOOR_AREA_M2, 2), "m²")
print("North roof:", round(NORTH_ROOF_AREA_M2, 2), "m²")
print("South roof:", round(SOUTH_ROOF_AREA_M2, 2), "m²")
print("Total roof:", round(TOTAL_ROOF_AREA_M2, 2), "m²")


# ------------------------------------------------------------
# 3. LIGHT CONVERSION ASSUMPTIONS
# ------------------------------------------------------------

# Approximate fraction of broadband solar energy in PAR.
# This is a literature-based starting assumption.

PAR_ENERGY_FRACTION = 0.45

# Approximate conversion from PAR energy to photon flux.

PHOTON_CONVERSION = 4.57  # micromol/J

# Provisional clear greenhouse roof PAR transmission.
# This is an assumption, not a measured material specification.

BASE_ROOF_PAR_TRANSMISSION = 0.85

# Simplified roof-to-floor factor.
# Assumes transmitted roof light contributes to the
# floor-area average without additional geometric losses.
# This is an idealized screening assumption.

ROOF_TO_FLOOR_FACTOR = 1.0


# ------------------------------------------------------------
# 4. LETTUCE LIGHT REQUIREMENTS
# ------------------------------------------------------------

LETTUCE_DLI_MIN = 12.0
LETTUCE_DLI_TARGET = 15.0
LETTUCE_DLI_MAX = 17.0

LOW_LIGHT_REFERENCE_MIN = 6.5
LOW_LIGHT_REFERENCE_PREFERRED = 9.7


# ------------------------------------------------------------
# 5. PANEL SPECIFICATIONS
# ------------------------------------------------------------

# APT = Average Photosynthetic Transmittance.
# Do not substitute AVT for APT.

PANEL_TYPES = {
    "OPV1": {
        "apt": 0.1649,
        "efficiency_pct": 3.5
    },

    "OPV2": {
        "apt": 0.2294,
        "efficiency_pct": 3.0
    }
}

COVERAGE_LEVELS = [20, 40, 60, 80]

ARRANGEMENTS = [
    "distributed",
    "south_priority"
]


# ------------------------------------------------------------
# 6. LOAD SOLAR RADIATION DATA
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
        f"Missing solar columns: {missing_columns}"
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
    raise ValueError("Duplicate solar timestamps detected.")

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
    raise ValueError("Missing roof radiation values detected.")

solar["north_POA_W_m2"] = (
    solar["north_POA_W_m2"].clip(lower=0)
)

solar["south_POA_W_m2"] = (
    solar["south_POA_W_m2"].clip(lower=0)
)

print("\nSolar records loaded:", len(solar))


# ------------------------------------------------------------
# 7. CONVERT UTC TO CALIFORNIA LOCAL TIME
# ------------------------------------------------------------

solar["timestamp_local"] = (
    solar["timestamp_utc"]
    .dt.tz_convert(LOCAL_TIMEZONE)
)

# Group using California calendar dates.
# This automatically accounts for daylight saving time.

solar["date"] = (
    solar["timestamp_local"].dt.date
)

print("California local timestamps created.")


# ------------------------------------------------------------
# 8. CONVERT ROOF RADIATION TO PAR
# ------------------------------------------------------------

# POA = Plane of Array irradiance.
#
# W/m² × PAR fraction gives estimated PAR energy
# in W/m².
#
# Multiplication by 4.57 converts PAR energy to
# micromol photons/m²/second.

solar["north_PAR_umol_m2_s"] = (
    solar["north_POA_W_m2"]
    * PAR_ENERGY_FRACTION
    * PHOTON_CONVERSION
)

solar["south_PAR_umol_m2_s"] = (
    solar["south_POA_W_m2"]
    * PAR_ENERGY_FRACTION
    * PHOTON_CONVERSION
)


# ------------------------------------------------------------
# 9. CREATE PANEL COVERAGE SCENARIOS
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
    "north_transmission": BASE_ROOF_PAR_TRANSMISSION,
    "south_transmission": BASE_ROOF_PAR_TRANSMISSION
})


for technology, panel in PANEL_TYPES.items():

    panel_apt = panel["apt"]

    for coverage_pct in COVERAGE_LEVELS:

        total_coverage = coverage_pct / 100

        for arrangement in ARRANGEMENTS:

            if arrangement == "distributed":

                # Equal coverage on both roof faces.

                north_coverage = total_coverage
                south_coverage = total_coverage

            elif arrangement == "south_priority":

                # Fill the south-facing roof first.
                # Remaining panel area goes on the north roof.

                south_coverage = min(
                    total_coverage * 2,
                    1.0
                )

                north_coverage = max(
                    total_coverage - 0.5,
                    0.0
                ) * 2

            else:
                raise ValueError("Unknown arrangement.")

            # Calculate effective PAR transmission.
            #
            # Uncovered roof uses baseline transmission.
            # Covered roof uses the panel APT.

            north_transmission = (
                (1 - north_coverage)
                * BASE_ROOF_PAR_TRANSMISSION
                + north_coverage * panel_apt
            )

            south_transmission = (
                (1 - south_coverage)
                * BASE_ROOF_PAR_TRANSMISSION
                + south_coverage * panel_apt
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
                "north_transmission": north_transmission,
                "south_transmission": south_transmission
            })


print("\nNumber of scenarios:", len(scenarios))


# ------------------------------------------------------------
# 10. CALCULATE TRANSMITTED LIGHT
# ------------------------------------------------------------

hourly_results = solar[
    [
        "timestamp_utc",
        "timestamp_local",
        "date",
        "north_POA_W_m2",
        "south_POA_W_m2",
        "north_PAR_umol_m2_s",
        "south_PAR_umol_m2_s"
    ]
].copy()


for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    north_transmission = scenario["north_transmission"]
    south_transmission = scenario["south_transmission"]

    # PAR energy transmitted through each roof face.

    north_transmitted_W_m2 = (
        solar["north_POA_W_m2"]
        * PAR_ENERGY_FRACTION
        * north_transmission
    )

    south_transmitted_W_m2 = (
        solar["south_POA_W_m2"]
        * PAR_ENERGY_FRACTION
        * south_transmission
    )

    # Convert roof-face radiation into a floor-area average.
    #
    # Both roof areas are included separately.

    transmitted_PAR_W_m2_floor = (
        north_transmitted_W_m2 * NORTH_ROOF_AREA_M2
        + south_transmitted_W_m2 * SOUTH_ROOF_AREA_M2
    ) / FLOOR_AREA_M2

    transmitted_PAR_W_m2_floor *= (
        ROOF_TO_FLOOR_FACTOR
    )

    # Convert PAR energy to PPFD.

    ppfd = (
        transmitted_PAR_W_m2_floor
        * PHOTON_CONVERSION
    )

    hourly_results[
        f"{scenario_id}_PPFD_umol_m2_s"
    ] = ppfd

    # Hourly PPFD contribution to daily light integral.
    #
    # PPFD × 3600 seconds / 1,000,000
    # = mol/m² for that hour.

    hourly_results[
        f"{scenario_id}_DLI_contribution"
    ] = (
        ppfd * 3600 / 1_000_000
    )


# ------------------------------------------------------------
# 11. CALCULATE DAILY DLI USING LOCAL CALENDAR DAYS
# ------------------------------------------------------------

dli_columns = [
    col for col in hourly_results.columns
    if col.endswith("_DLI_contribution")
]

daily = (
    hourly_results
    .groupby("date")[dli_columns]
    .sum()
)

# Count the hourly records belonging to each local date.

daily["hours_in_day"] = (
    hourly_results
    .groupby("date")
    .size()
)

# Determine how many UTC hours belong to each
# California local calendar day.
#
# Most days have 24 hours.
# Daylight-saving transition days have 23 or 25.

expected_hours = {}

for day in daily.index:

    local_start = pd.Timestamp(day).tz_localize(
        LOCAL_TIMEZONE
    )

    local_end = (
        pd.Timestamp(day) + pd.Timedelta(days=1)
    ).tz_localize(LOCAL_TIMEZONE)

    utc_start = local_start.tz_convert("UTC")
    utc_end = local_end.tz_convert("UTC")

    hours = (
        utc_end - utc_start
    ).total_seconds() / 3600

    expected_hours[day] = int(hours)


daily["expected_hours"] = pd.Series(
    expected_hours
)

daily["complete_day"] = (
    daily["hours_in_day"]
    == daily["expected_hours"]
)

complete_daily = daily[
    daily["complete_day"]
].copy()

if complete_daily.empty:
    raise ValueError(
        "No complete California local days available."
    )

print("\nDaily DLI calculated.")
print("Total local dates:", len(daily))
print("Complete local days:", len(complete_daily))
print(
    "Excluded incomplete dates:",
    len(daily) - len(complete_daily)
)


# ------------------------------------------------------------
# 12. MONTHLY DLI
# ------------------------------------------------------------

monthly_input = complete_daily.copy()

monthly_input.index = pd.to_datetime(
    monthly_input.index
)

monthly_input["year"] = monthly_input.index.year
monthly_input["month"] = monthly_input.index.month

monthly = (
    monthly_input
    .groupby(["year", "month"])[dli_columns]
    .mean()
)

monthly = monthly.rename(
    columns={
        col: col.replace(
            "_DLI_contribution",
            "_mean_DLI_mol_m2_day"
        )
        for col in dli_columns
    }
)

monthly["complete_days"] = (
    monthly_input
    .groupby(["year", "month"])
    .size()
)


# ------------------------------------------------------------
# 13. ANNUAL DLI
# ------------------------------------------------------------

annual_input = complete_daily.copy()

annual_input.index = pd.to_datetime(
    annual_input.index
)

annual_input["year"] = annual_input.index.year

annual = (
    annual_input
    .groupby("year")[dli_columns]
    .mean()
)

annual = annual.rename(
    columns={
        col: col.replace(
            "_DLI_contribution",
            "_mean_DLI_mol_m2_day"
        )
        for col in dli_columns
    }
)

annual["complete_days"] = (
    annual_input
    .groupby("year")
    .size()
)


# ------------------------------------------------------------
# 14. SCENARIO PERFORMANCE SUMMARY
# ------------------------------------------------------------

scenario_summary_rows = []

baseline_column = (
    "Baseline_0pct_DLI_contribution"
)

baseline_mean = (
    complete_daily[baseline_column].mean()
)


for scenario in scenarios:

    scenario_id = scenario["scenario_id"]

    dli_column = (
        f"{scenario_id}_DLI_contribution"
    )

    dli_values = complete_daily[dli_column]

    within_range = (
        (dli_values >= LETTUCE_DLI_MIN)
        & (dli_values <= LETTUCE_DLI_MAX)
    )

    scenario_summary_rows.append({

        "scenario_id": scenario_id,

        "technology": scenario["technology"],

        "coverage_pct": scenario["coverage_pct"],

        "arrangement": scenario["arrangement"],

        "north_coverage_pct": (
            scenario["north_coverage"] * 100
        ),

        "south_coverage_pct": (
            scenario["south_coverage"] * 100
        ),

        "north_PAR_transmission_pct": (
            scenario["north_transmission"] * 100
        ),

        "south_PAR_transmission_pct": (
            scenario["south_transmission"] * 100
        ),

        "mean_DLI": dli_values.mean(),

        "median_DLI": dli_values.median(),

        "days_below_12": (
            dli_values < LETTUCE_DLI_MIN
        ).sum(),

        "days_within_12_17": within_range.sum(),

        "days_above_17": (
            dli_values > LETTUCE_DLI_MAX
        ).sum(),

        "percentage_days_within_12_17": (
            within_range.mean() * 100
        ),

        "mean_DLI_difference_from_baseline": (
            dli_values.mean() - baseline_mean
        )
    })


summary = pd.DataFrame(
    scenario_summary_rows
)


# ------------------------------------------------------------
# 15. SAVE MODEL ASSUMPTIONS
# ------------------------------------------------------------

assumptions = pd.DataFrame([

    {
        "parameter": "PAR energy fraction",
        "value": PAR_ENERGY_FRACTION,
        "unit": "fraction",
        "status": "Literature-based approximation"
    },

    {
        "parameter": "Photon conversion",
        "value": PHOTON_CONVERSION,
        "unit": "micromol/J",
        "status": "Literature-based approximation"
    },

    {
        "parameter": "Baseline roof PAR transmission",
        "value": BASE_ROOF_PAR_TRANSMISSION,
        "unit": "fraction",
        "status": "Provisional assumption; verify glazing"
    },

    {
        "parameter": "Roof-to-floor factor",
        "value": ROOF_TO_FLOOR_FACTOR,
        "unit": "factor",
        "status": "Idealized upper-bound simplification"
    },

    {
        "parameter": "Lettuce minimum DLI",
        "value": LETTUCE_DLI_MIN,
        "unit": "mol/m²/day",
        "status": "Phase 3 literature reference"
    },

    {
        "parameter": "Lettuce central DLI",
        "value": LETTUCE_DLI_TARGET,
        "unit": "mol/m²/day",
        "status": "Project-selected midpoint"
    },

    {
        "parameter": "Lettuce upper reference DLI",
        "value": LETTUCE_DLI_MAX,
        "unit": "mol/m²/day",
        "status": "Phase 3 literature reference"
    },

    {
        "parameter": "Local timezone",
        "value": LOCAL_TIMEZONE,
        "unit": "timezone",
        "status": "California local calendar time"
    }
])


# ------------------------------------------------------------
# 16. SAVE OUTPUT FILES
# ------------------------------------------------------------

hourly_results.to_csv(
    OUTPUT_FOLDER / "crop_light_hourly.csv",
    index=False
)

daily.to_csv(
    OUTPUT_FOLDER / "crop_light_daily.csv",
    index_label="local_date"
)

monthly.to_csv(
    OUTPUT_FOLDER / "crop_light_monthly.csv",
    index_label=["year", "month"]
)

annual.to_csv(
    OUTPUT_FOLDER / "crop_light_annual.csv",
    index_label="year"
)

summary.to_csv(
    OUTPUT_FOLDER / "crop_light_scenario_summary.csv",
    index=False
)

assumptions.to_csv(
    OUTPUT_FOLDER / "crop_light_assumptions.csv",
    index=False
)


# ------------------------------------------------------------
# 17. DISPLAY RESULTS
# ------------------------------------------------------------

print("\n================================================")
print("CLEARGROWTH CROP LIGHT MODEL COMPLETE")
print("================================================")

print("\nBaseline average DLI:")

print(
    round(baseline_mean, 2),
    "mol/m²/day"
)

print("\nScenario comparison:")

display_columns = [
    "scenario_id",
    "mean_DLI",
    "percentage_days_within_12_17",
    "days_below_12",
    "days_above_17"
]

print(
    summary[display_columns]
    .round(2)
    .to_string(index=False)
)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\nGenerated files:")
print("- crop_light_hourly.csv")
print("- crop_light_daily.csv")
print("- crop_light_monthly.csv")
print("- crop_light_annual.csv")
print("- crop_light_scenario_summary.csv")
print("- crop_light_assumptions.csv")

print("\nModel execution finished.")
