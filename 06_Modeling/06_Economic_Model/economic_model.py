
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CLEARGROWTH 2.0
# MODEL 5: ECONOMIC MODEL
#
# Estimates cooling-related electricity costs for each
# greenhouse configuration.
#
# IMPORTANT:
# This is an initial operating-cost model, not a full
# lifecycle financial analysis.
# ============================================================

print("\nStarting ClearGrowth Economic Model...")


# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ELECTRICITY_FILE = (
    PROJECT_ROOT
    / "06_Modeling"
    / "04_Electricity_Model"
    / "outputs"
    / "electricity_hourly.csv"
)

THERMAL_FILE = (
    PROJECT_ROOT
    / "06_Modeling"
    / "05_Thermal_Model"
    / "outputs"
    / "thermal_hourly.csv"
)

OUTPUT_FOLDER = Path(__file__).parent / "outputs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. ECONOMIC ASSUMPTIONS
# ------------------------------------------------------------

# Provisional blended electricity price.
# This is NOT an exact hourly PG&E tariff calculation.
# Replace it after confirming the applicable tariff and
# its time-of-use periods.

BASE_ELECTRICITY_RATE = 0.42

# Sensitivity analysis for electricity prices.

ELECTRICITY_RATES = [
    0.35,
    0.42,
    0.50
]

# Assumed cooling-system coefficient of performance.
# COP = cooling energy delivered / electrical energy used.
#
# This is a provisional assumption, not a measured
# specification for a selected cooling system.

COOLING_COP = 3.0

# We do not currently model compensation for excess
# electricity exported to the grid.

EXPORT_CREDIT_PER_KWH = 0.0


# ------------------------------------------------------------
# 3. CHECK INPUT FILES
# ------------------------------------------------------------

for file in [ELECTRICITY_FILE, THERMAL_FILE]:

    if not file.exists():
        raise FileNotFoundError(
            f"Required input file not found:\n{file}"
        )


# ------------------------------------------------------------
# 4. LOAD MODEL OUTPUTS
# ------------------------------------------------------------

electricity = pd.read_csv(ELECTRICITY_FILE)

thermal = pd.read_csv(THERMAL_FILE)

required_electricity = [
    "timestamp_utc",
    "local_year"
]

required_thermal = [
    "timestamp_utc",
    "local_year"
]

for col in required_electricity:

    if col not in electricity.columns:
        raise ValueError(
            f"Electricity file missing column: {col}"
        )

for col in required_thermal:

    if col not in thermal.columns:
        raise ValueError(
            f"Thermal file missing column: {col}"
        )


# ------------------------------------------------------------
# 5. STANDARDIZE TIMESTAMPS
# ------------------------------------------------------------

electricity["timestamp_utc"] = pd.to_datetime(
    electricity["timestamp_utc"],
    utc=True
)

thermal["timestamp_utc"] = pd.to_datetime(
    thermal["timestamp_utc"],
    utc=True
)

electricity = electricity.sort_values(
    "timestamp_utc"
)

thermal = thermal.sort_values(
    "timestamp_utc"
)

if electricity["timestamp_utc"].duplicated().any():
    raise ValueError(
        "Duplicate timestamps in electricity data."
    )

if thermal["timestamp_utc"].duplicated().any():
    raise ValueError(
        "Duplicate timestamps in thermal data."
    )


# ------------------------------------------------------------
# 6. MATCH THE TWO MODELS
# ------------------------------------------------------------

data = pd.merge(
    electricity,
    thermal,
    on="timestamp_utc",
    how="inner",
    suffixes=("_electricity", "_thermal"),
    validate="one_to_one"
)

if len(data) != len(electricity):
    raise ValueError(
        "Not all electricity records matched thermal records. "
        "Check the timestamps in Models 3 and 4."
    )

print("\nMatched hourly records:", len(data))


# Use the local year from the electricity model.

data["local_year"] = data["local_year_electricity"]


# ------------------------------------------------------------
# 7. IDENTIFY THE 17 CONFIGURATIONS
# ------------------------------------------------------------

generation_columns = [
    col for col in electricity.columns
    if col.endswith("_total_DC_kWh")
]

scenario_ids = [
    col.replace("_total_DC_kWh", "")
    for col in generation_columns
]

if len(scenario_ids) != 17:
    raise ValueError(
        f"Expected 17 configurations, found {len(scenario_ids)}. "
        "Check the electricity model output."
    )

print("Configurations identified:", len(scenario_ids))


# ------------------------------------------------------------
# 8. CALCULATE COOLING ELECTRICITY AND GRID IMPORTS
# ------------------------------------------------------------

if COOLING_COP <= 0:
    raise ValueError("Cooling COP must be greater than zero.")

for scenario_id in scenario_ids:

    generation_column = (
        f"{scenario_id}_total_DC_kWh"
    )

    cooling_column = (
        f"{scenario_id}_cooling_energy_kWh"
    )

    if generation_column not in data.columns:
        raise ValueError(
            f"Missing generation column: {generation_column}"
        )

    if cooling_column not in data.columns:
        raise ValueError(
            f"Missing cooling column: {cooling_column}"
        )

    # Gross DC generation from Model 3.

    generation = (
        pd.to_numeric(
            data[generation_column],
            errors="coerce"
        ).clip(lower=0)
    )

    # Cooling energy from Model 4 is thermal energy.
    # Convert it into estimated electrical consumption.

    cooling_thermal = (
        pd.to_numeric(
            data[cooling_column],
            errors="coerce"
        ).clip(lower=0)
    )

    cooling_electricity = (
        cooling_thermal / COOLING_COP
    )

    # This first model assumes generated electricity can
    # offset cooling electricity during the same hour.
    #
    # It does not yet model inverter conversion, battery
    # storage, export compensation, or other equipment loads.

    solar_used_for_cooling = np.minimum(
        generation,
        cooling_electricity
    )

    grid_import = np.maximum(
        cooling_electricity - generation,
        0
    )

    excess_generation = np.maximum(
        generation - cooling_electricity,
        0
    )

    data[
        f"{scenario_id}_cooling_electricity_kWh"
    ] = cooling_electricity

    data[
        f"{scenario_id}_solar_used_kWh"
    ] = solar_used_for_cooling

    data[
        f"{scenario_id}_grid_import_kWh"
    ] = grid_import

    data[
        f"{scenario_id}_excess_generation_kWh"
    ] = excess_generation


# ------------------------------------------------------------
# 9. CALCULATE HOURLY ELECTRICITY COSTS
# ------------------------------------------------------------

for rate in ELECTRICITY_RATES:

    rate_label = str(rate).replace(".", "_")

    for scenario_id in scenario_ids:

        import_column = (
            f"{scenario_id}_grid_import_kWh"
        )

        data[
            f"{scenario_id}_cost_at_{rate_label}"
        ] = (
            data[import_column] * rate
        )


# ------------------------------------------------------------
# 10. CALCULATE BASELINE COST
# ------------------------------------------------------------

baseline_id = "Baseline_0pct"

baseline_import_column = (
    f"{baseline_id}_grid_import_kWh"
)

if baseline_import_column not in data.columns:
    raise ValueError(
        "Baseline cooling electricity was not found."
    )

data["baseline_cooling_cost"] = (
    data[baseline_import_column]
    * BASE_ELECTRICITY_RATE
)


# ------------------------------------------------------------
# 11. CALCULATE ANNUAL ECONOMIC RESULTS
# ------------------------------------------------------------

annual_rows = []

for year, year_data in data.groupby("local_year"):

    baseline_cost = (
        year_data["baseline_cooling_cost"].sum()
    )

    for scenario_id in scenario_ids:

        import_column = (
            f"{scenario_id}_grid_import_kWh"
        )

        generation_column = (
            f"{scenario_id}_total_DC_kWh"
        )

        cooling_column = (
            f"{scenario_id}_cooling_electricity_kWh"
        )

        excess_column = (
            f"{scenario_id}_excess_generation_kWh"
        )

        grid_energy = (
            year_data[import_column].sum()
        )

        generation = (
            year_data[generation_column].sum()
        )

        cooling_electricity = (
            year_data[cooling_column].sum()
        )

        excess_generation = (
            year_data[excess_column].sum()
        )

        estimated_cost = (
            grid_energy * BASE_ELECTRICITY_RATE
        )

        savings = (
            baseline_cost - estimated_cost
        )

        savings_percentage = (
            savings / baseline_cost * 100
            if baseline_cost > 0
            else 0
        )

        annual_rows.append({

            "year": year,

            "scenario_id": scenario_id,

            "PV_generation_DC_kWh": generation,

            "cooling_electricity_kWh": (
                cooling_electricity
            ),

            "grid_import_kWh": grid_energy,

            "excess_generation_kWh": (
                excess_generation
            ),

            "baseline_cooling_cost_USD": (
                baseline_cost
            ),

            "estimated_cooling_cost_USD": (
                estimated_cost
            ),

            "estimated_savings_USD": savings,

            "estimated_savings_pct": (
                savings_percentage
            )
        })


annual_results = pd.DataFrame(annual_rows)


# ------------------------------------------------------------
# 12. CREATE OVERALL SCENARIO SUMMARY
# ------------------------------------------------------------

summary_rows = []

for scenario_id in scenario_ids:

    scenario_data = annual_results[
        annual_results["scenario_id"] == scenario_id
    ]

    summary_rows.append({

        "scenario_id": scenario_id,

        "mean_annual_generation_DC_kWh": (
            scenario_data[
                "PV_generation_DC_kWh"
            ].mean()
        ),

        "mean_annual_cooling_electricity_kWh": (
            scenario_data[
                "cooling_electricity_kWh"
            ].mean()
        ),

        "mean_annual_grid_import_kWh": (
            scenario_data[
                "grid_import_kWh"
            ].mean()
        ),

        "mean_annual_excess_generation_kWh": (
            scenario_data[
                "excess_generation_kWh"
            ].mean()
        ),

        "mean_annual_cooling_cost_USD": (
            scenario_data[
                "estimated_cooling_cost_USD"
            ].mean()
        ),

        "mean_annual_savings_USD": (
            scenario_data[
                "estimated_savings_USD"
            ].mean()
        ),

        "mean_annual_savings_pct": (
            scenario_data[
                "estimated_savings_pct"
            ].mean()
        )
    })


summary = pd.DataFrame(summary_rows)


# ------------------------------------------------------------
# 13. ELECTRICITY PRICE SENSITIVITY ANALYSIS
# ------------------------------------------------------------

sensitivity_rows = []

for rate in ELECTRICITY_RATES:

    baseline_cost = (
        data[baseline_import_column].sum() * rate
    )

    for scenario_id in scenario_ids:

        import_column = (
            f"{scenario_id}_grid_import_kWh"
        )

        total_import = data[import_column].sum()

        total_cost = total_import * rate

        total_savings = (
            baseline_cost - total_cost
        )

        sensitivity_rows.append({

            "electricity_rate_USD_per_kWh": rate,

            "scenario_id": scenario_id,

            "total_grid_import_kWh_2016_2025": (
                total_import
            ),

            "total_cost_USD_2016_2025": (
                total_cost
            ),

            "total_baseline_cost_USD_2016_2025": (
                baseline_cost
            ),

            "total_savings_USD_2016_2025": (
                total_savings
            )
        })


sensitivity = pd.DataFrame(sensitivity_rows)


# ------------------------------------------------------------
# 14. MODEL ASSUMPTIONS
# ------------------------------------------------------------

assumptions = pd.DataFrame([

    {
        "parameter": "Base electricity rate",
        "value": BASE_ELECTRICITY_RATE,
        "unit": "USD/kWh",
        "status": "Provisional blended-rate assumption"
    },

    {
        "parameter": "Cooling COP",
        "value": COOLING_COP,
        "unit": "ratio",
        "status": "Provisional cooling-system assumption"
    },

    {
        "parameter": "Export credit",
        "value": EXPORT_CREDIT_PER_KWH,
        "unit": "USD/kWh",
        "status": "No export revenue included"
    },

    {
        "parameter": "Generation",
        "value": "Gross DC electricity",
        "unit": "category",
        "status": "Before inverter and system losses"
    },

    {
        "parameter": "Energy demand included",
        "value": "Cooling electricity only",
        "unit": "category",
        "status": "Other equipment loads excluded"
    },

    {
        "parameter": "Solar matching",
        "value": "Same-hour matching",
        "unit": "category",
        "status": "No battery storage modeled"
    },

    {
        "parameter": "Installation costs",
        "value": "Not included",
        "unit": "category",
        "status": "Requires verified project-specific inputs"
    },

    {
        "parameter": "Maintenance costs",
        "value": "Not included",
        "unit": "category",
        "status": "Requires verified project-specific inputs"
    }

])


# ------------------------------------------------------------
# 15. SAVE OUTPUTS
# ------------------------------------------------------------

data.to_csv(
    OUTPUT_FOLDER / "economic_hourly.csv",
    index=False
)

annual_results.to_csv(
    OUTPUT_FOLDER / "economic_annual.csv",
    index=False
)

summary.to_csv(
    OUTPUT_FOLDER / "economic_scenario_summary.csv",
    index=False
)

sensitivity.to_csv(
    OUTPUT_FOLDER / "economic_price_sensitivity.csv",
    index=False
)

assumptions.to_csv(
    OUTPUT_FOLDER / "economic_assumptions.csv",
    index=False
)


# ------------------------------------------------------------
# 16. DISPLAY RESULTS
# ------------------------------------------------------------

print("\n================================================")
print("CLEARGROWTH ECONOMIC MODEL COMPLETE")
print("================================================")

print("\nMean annual cooling costs and savings:")

display_columns = [
    "scenario_id",
    "mean_annual_cooling_cost_USD",
    "mean_annual_savings_USD",
    "mean_annual_savings_pct"
]

print(
    summary[display_columns]
    .round(2)
    .to_string(index=False)
)

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\nGenerated files:")
print("- economic_hourly.csv")
print("- economic_annual.csv")
print("- economic_scenario_summary.csv")
print("- economic_price_sensitivity.csv")
print("- economic_assumptions.csv")

print("\nModel execution finished.")
