
from pathlib import Path
import pandas as pd
import sys

# ============================================================
# CLEARGROWTH 2.0 - MASTER DATASET INTEGRATION
# Combines the five modeling components into 17 scenarios
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_ROOT = PROJECT_ROOT / "06_Modeling"

OUTPUT_DIR = (
    MODEL_ROOT
    / "07_Integration_and_Optimization"
    / "outputs"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_SCENARIOS = 17


def load_csv(relative_path):
    """Load a CSV and stop with a useful error if missing."""

    path = MODEL_ROOT / relative_path

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    print(f"Loading: {path.relative_to(PROJECT_ROOT)}")
    return pd.read_csv(path)


def check_scenario_data(df, name):
    """Check scenario IDs and duplicates."""

    if "scenario_id" not in df.columns:
        raise ValueError(f"{name} has no scenario_id column.")

    if df["scenario_id"].isna().any():
        raise ValueError(f"{name} contains missing scenario IDs.")

    duplicates = df["scenario_id"].duplicated()

    if duplicates.any():
        repeated = df.loc[duplicates, "scenario_id"].tolist()
        raise ValueError(
            f"{name} has duplicate scenario IDs: {repeated}"
        )

    if len(df) != EXPECTED_SCENARIOS:
        raise ValueError(
            f"{name} has {len(df)} scenarios; "
            f"expected {EXPECTED_SCENARIOS}."
        )


def merge_scenarios(master, new_data, name):
    """Merge two scenario datasets using exact scenario IDs."""

    check_scenario_data(new_data, name)

    master_ids = set(master["scenario_id"])
    new_ids = set(new_data["scenario_id"])

    if master_ids != new_ids:
        missing = sorted(master_ids - new_ids)
        extra = sorted(new_ids - master_ids)

        raise ValueError(
            f"Scenario mismatch in {name}.\n"
            f"Missing: {missing}\n"
            f"Extra: {extra}"
        )

    return master.merge(
        new_data,
        on="scenario_id",
        how="inner",
        validate="one_to_one"
    )


def main():

    print("\n" + "=" * 70)
    print("CLEARGROWTH 2.0 - MASTER DATASET INTEGRATION")
    print("=" * 70)

    # --------------------------------------------------------
    # 1. GREENHOUSE CONFIGURATION DATA
    # --------------------------------------------------------

    configurations = load_csv(
        "04_Electricity_Model/outputs/electricity_scenarios.csv"
    )

    check_scenario_data(configurations, "Configurations")

    master = configurations.copy()

    # --------------------------------------------------------
    # 2. CROP LIGHT MODEL
    # --------------------------------------------------------

    crop = load_csv(
        "03_Crop_Light_Model/outputs/crop_light_scenario_summary.csv"
    )

    crop_columns = [
        "scenario_id",
        "mean_DLI",
        "median_DLI",
        "days_below_12",
        "days_within_12_17",
        "days_above_17",
        "percentage_days_within_12_17",
        "mean_DLI_difference_from_baseline",
        "north_PAR_transmission_pct",
        "south_PAR_transmission_pct"
    ]

    crop = crop[crop_columns]

    master = merge_scenarios(
        master, crop, "Crop light model"
    )

    # --------------------------------------------------------
    # 3. ELECTRICITY MODEL
    # --------------------------------------------------------

    electricity = load_csv(
        "04_Electricity_Model/outputs/electricity_scenario_summary.csv"
    )

    electricity_columns = [
        "scenario_id",
        "total_DC_generation_2016_2025_kWh",
        "mean_annual_DC_generation_kWh",
        "minimum_annual_DC_generation_kWh",
        "maximum_annual_DC_generation_kWh",
        "generation_per_PV_area_kWh_m2_year"
    ]

    electricity = electricity[electricity_columns]

    master = merge_scenarios(
        master, electricity, "Electricity model"
    )

    # --------------------------------------------------------
    # 4. THERMAL MODEL
    # --------------------------------------------------------

    thermal = load_csv(
        "05_Thermal_Model/outputs/thermal_scenario_summary.csv"
    )

    thermal_columns = [
        "scenario_id",
        "mean_indoor_temperature_C",
        "maximum_indoor_temperature_C",
        "hours_above_24C",
        "hours_above_28C",
        "total_cooling_energy_2016_2025_kWh_thermal",
        "mean_annual_cooling_kWh_thermal",
        "maximum_annual_cooling_kWh_thermal"
    ]

    thermal = thermal[thermal_columns]

    master = merge_scenarios(
        master, thermal, "Thermal model"
    )

    # --------------------------------------------------------
    # 5. ECONOMIC MODEL
    # --------------------------------------------------------

    economic = load_csv(
        "06_Economic_Model/outputs/economic_scenario_summary.csv"
    )

    economic_columns = [
        "scenario_id",
        "mean_annual_generation_DC_kWh",
        "mean_annual_cooling_electricity_kWh",
        "mean_annual_grid_import_kWh",
        "mean_annual_excess_generation_kWh",
        "mean_annual_cooling_cost_USD",
        "mean_annual_savings_USD",
        "mean_annual_savings_pct"
    ]

    economic = economic[economic_columns]

    master = merge_scenarios(
        master, economic, "Economic model"
    )

    # --------------------------------------------------------
    # 6. SOLAR RADIATION MODEL
    # --------------------------------------------------------

    solar = load_csv(
        "02_Solar_Radiation_Model/outputs/solar_radiation_annual.csv"
    )

    required_solar_columns = [
        "year",
        "GHI_kWh_m2",
        "north_POA_kWh_m2",
        "south_POA_kWh_m2"
    ]

    missing_solar = [
        col for col in required_solar_columns
        if col not in solar.columns
    ]

    if missing_solar:
        raise ValueError(
            f"Solar dataset missing columns: {missing_solar}"
        )

    if solar["year"].nunique() != 10:
        print(
            "WARNING: Solar annual data does not contain "
            "exactly 10 unique years."
        )

    # These are shared weather-resource indicators,
    # averaged over the available years.
    solar_summary = {
        "mean_annual_GHI_kWh_m2": solar["GHI_kWh_m2"].mean(),
        "mean_annual_north_POA_kWh_m2":
            solar["north_POA_kWh_m2"].mean(),
        "mean_annual_south_POA_kWh_m2":
            solar["south_POA_kWh_m2"].mean()
    }

    for column, value in solar_summary.items():
        master[column] = value

    # --------------------------------------------------------
    # 7. SORT AND ORGANIZE
    # --------------------------------------------------------

    master = master.sort_values(
        ["technology", "coverage_pct", "arrangement"],
        na_position="first"
    ).reset_index(drop=True)

    # --------------------------------------------------------
    # 8. VALIDATION CHECKS
    # --------------------------------------------------------

    print("\nRunning integration checks...")

    if len(master) != EXPECTED_SCENARIOS:
        raise ValueError(
            f"Master dataset contains {len(master)} rows, "
            f"not {EXPECTED_SCENARIOS}."
        )

    if master["scenario_id"].duplicated().any():
        raise ValueError(
            "Duplicate scenario IDs found in master dataset."
        )

    numeric_columns = master.select_dtypes(
        include="number"
    ).columns

    missing_counts = master[numeric_columns].isna().sum()

    missing_numeric = missing_counts[
        missing_counts > 0
    ]

    # Compare generation values from the electricity
    # and economic models. They should be comparable,
    # but retain both original columns for inspection.
    master["generation_difference_kWh"] = (
        master["mean_annual_DC_generation_kWh"]
        - master["mean_annual_generation_DC_kWh"]
    )

    generation_difference = (
        master["generation_difference_kWh"].abs().max()
    )

    # Check that the cooling energy units remain separate.
    print(
        "Thermal cooling is retained in kWh thermal; "
        "economic cooling is retained in kWh electrical."
    )

    # --------------------------------------------------------
    # 9. EXPORT MASTER DATASET
    # --------------------------------------------------------

    output_file = (
        OUTPUT_DIR / "cleargrowth_master_dataset.csv"
    )

    master.to_csv(output_file, index=False)

    # --------------------------------------------------------
    # 10. EXPORT VALIDATION REPORT
    # --------------------------------------------------------

    report_file = OUTPUT_DIR / "integration_validation_report.txt"

    with open(report_file, "w", encoding="utf-8") as report:

        report.write("CLEARGROWTH 2.0 - INTEGRATION VALIDATION\n")
        report.write("=" * 55 + "\n\n")

        report.write(f"Total scenarios: {len(master)}\n")
        report.write(
            f"Unique scenarios: {master['scenario_id'].nunique()}\n"
        )

        report.write(
            f"Duplicate scenario IDs: "
            f"{master['scenario_id'].duplicated().sum()}\n"
        )

        report.write(
            f"Maximum generation difference: "
            f"{generation_difference:.8f} kWh/year\n\n"
        )

        report.write("Missing numeric values:\n")

        if missing_numeric.empty:
            report.write("None\n")
        else:
            report.write(missing_numeric.to_string() + "\n")

        report.write("\nScenario IDs:\n")

        for scenario in master["scenario_id"]:
            report.write(f"- {scenario}\n")

        report.write("\nSolar resource averages:\n")

        for column, value in solar_summary.items():
            report.write(f"{column}: {value:.4f}\n")

        report.write(
            "\nNOTE: This report checks dataset integration. "
            "It does not establish physical model validation.\n"
        )

    # --------------------------------------------------------
    # 11. TERMINAL SUMMARY
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("INTEGRATION COMPLETED")
    print("=" * 70)

    print(f"Master dataset: {output_file}")
    print(f"Validation report: {report_file}")

    print(f"\nTotal scenarios: {len(master)}")
    print(f"Total columns: {len(master.columns)}")

    print(
        "\nMaximum difference between electricity-model "
        "and economic-model generation: "
        f"{generation_difference:.8f} kWh/year"
    )

    if missing_numeric.empty:
        print("Missing numeric values: None")
    else:
        print("\nWARNING - Missing numeric values:")
        print(missing_numeric)

    print("\nPreview:")
    print(
        master[
            [
                "scenario_id",
                "mean_DLI",
                "mean_annual_DC_generation_kWh",
                "mean_indoor_temperature_C",
                "mean_annual_savings_USD"
            ]
        ].to_string(index=False)
    )

    print("\n" + "=" * 70)
    print("MASTER DATASET READY FOR VALIDATION")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nINTEGRATION FAILED")
        print(error)
        sys.exit(1)
