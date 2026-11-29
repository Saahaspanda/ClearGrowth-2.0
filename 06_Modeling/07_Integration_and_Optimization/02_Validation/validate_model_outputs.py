
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3] / "06_Modeling"

print("=" * 75)
print("CLEARGROWTH 2.0 - TEMPORAL AND DATA VALIDATION")
print("=" * 75)


def load(relative_path):
    path = ROOT / relative_path

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return pd.read_csv(path)


# ---------------------------------------------------------
# 1. CHECK ANNUAL YEAR RANGES
# ---------------------------------------------------------

annual_files = {
    "Solar": (
        "02_Solar_Radiation_Model/outputs/solar_radiation_annual.csv",
        "year"
    ),
    "Crop": (
        "03_Crop_Light_Model/outputs/crop_light_annual.csv",
        "year"
    ),
    "Electricity": (
        "04_Electricity_Model/outputs/electricity_annual.csv",
        "local_year"
    ),
    "Thermal": (
        "05_Thermal_Model/outputs/thermal_annual.csv",
        "local_year"
    ),
    "Economic": (
        "06_Economic_Model/outputs/economic_annual.csv",
        "year"
    )
}

print("\n1. ANNUAL YEAR COVERAGE")
print("-" * 75)

for name, (path, year_column) in annual_files.items():

    df = load(path)
    years = sorted(
    pd.to_numeric(df[year_column], errors="coerce")
    .dropna()
    .astype(int)
    .unique()
)

    print(f"\n{name}")
    print(f"Rows: {len(df)}")
    print(f"Years: {years}")

    if years:
        print(f"First year: {years[0]}")
        print(f"Last year: {years[-1]}")

        unexpected = [
            year for year in years
            if year < 2016 or year > 2025
        ]

        if unexpected:
            print(f"WARNING: Years outside 2016-2025: {unexpected}")
        else:
            print("Year range: Within 2016-2025")


# ---------------------------------------------------------
# 2. CHECK ECONOMIC ANNUAL ROW COUNTS
# ---------------------------------------------------------

print("\n\n2. ECONOMIC ANNUAL SCENARIO COUNTS")
print("-" * 75)

economic = load(
    "06_Economic_Model/outputs/economic_annual.csv"
)

counts = economic.groupby("year")["scenario_id"].nunique()

print(counts.to_string())

print("\nExpected scenarios per year: 17")

# ---------------------------------------------------------
# 3. CHECK HOURLY TIMESTAMP ALIGNMENT
# ---------------------------------------------------------

print("\n\n3. HOURLY TIMESTAMP ALIGNMENT")
print("-" * 75)

hourly_files = {
    "Solar": "02_Solar_Radiation_Model/outputs/solar_radiation_hourly.csv",
    "Crop": "03_Crop_Light_Model/outputs/crop_light_hourly.csv",
    "Electricity": "04_Electricity_Model/outputs/electricity_hourly.csv",
    "Thermal": "05_Thermal_Model/outputs/thermal_hourly.csv",
    "Economic": "06_Economic_Model/outputs/economic_hourly.csv"
}

timestamp_sets = {}

for name, path in hourly_files.items():

    df = load(path)

    if "timestamp_utc" not in df.columns:
        print(f"{name}: timestamp_utc missing")
        continue

    timestamps = pd.to_datetime(
        df["timestamp_utc"],
        errors="coerce",
        utc=True
    )

    timestamp_sets[name] = set(timestamps.dropna())

    print(f"\n{name}")
    print(f"Rows: {len(df)}")
    print(f"Unique timestamps: {timestamps.nunique()}")
    print(f"Invalid timestamps: {timestamps.isna().sum()}")
    print(f"Duplicate timestamps: {timestamps.duplicated().sum()}")
    print(f"First timestamp: {timestamps.min()}")
    print(f"Last timestamp: {timestamps.max()}")

if timestamp_sets:

    common = set.intersection(*timestamp_sets.values())

    print("\nCommon timestamps across all hourly models:")
    print(len(common))

    for name, timestamps in timestamp_sets.items():
        print(
            f"{name} unmatched timestamps: "
            f"{len(timestamps - common)}"
        )


# ---------------------------------------------------------
# 4. CHECK CROP DAILY COMPLETENESS
# ---------------------------------------------------------

print("\n\n4. CROP DAILY DATA COMPLETENESS")
print("-" * 75)

daily = load(
    "03_Crop_Light_Model/outputs/crop_light_daily.csv"
)

print(f"Total daily rows: {len(daily)}")

if "complete_day" in daily.columns:

    complete = daily["complete_day"].astype(str).str.lower()

    print(f"Complete days: {(complete == 'true').sum()}")
    print(f"Incomplete days: {(complete == 'false').sum()}")

if "hours_in_day" in daily.columns:
    print(
        "Minimum hours recorded in a day:",
        daily["hours_in_day"].min()
    )

    print(
        "Maximum hours recorded in a day:",
        daily["hours_in_day"].max()
    )


# ---------------------------------------------------------
# 5. CHECK CROP DLI VALUES
# ---------------------------------------------------------

print("\n\n5. CROP DLI RANGE")
print("-" * 75)

crop = load(
    "03_Crop_Light_Model/outputs/crop_light_scenario_summary.csv"
)

print(
    crop[
        [
            "scenario_id",
            "mean_DLI",
            "days_below_12",
            "days_within_12_17",
            "days_above_17"
        ]
    ].to_string(index=False)
)


# ---------------------------------------------------------
# 6. CHECK GENERATION CONSISTENCY
# ---------------------------------------------------------

print("\n\n6. ELECTRICITY VS ECONOMIC GENERATION")
print("-" * 75)

electricity = load(
    "04_Electricity_Model/outputs/electricity_scenario_summary.csv"
)

economic_summary = load(
    "06_Economic_Model/outputs/economic_scenario_summary.csv"
)

comparison = electricity[
    ["scenario_id", "mean_annual_DC_generation_kWh"]
].merge(
    economic_summary[
        ["scenario_id", "mean_annual_generation_DC_kWh"]
    ],
    on="scenario_id",
    validate="one_to_one"
)

comparison["difference_kWh"] = (
    comparison["mean_annual_DC_generation_kWh"]
    - comparison["mean_annual_generation_DC_kWh"]
)

print(
    "Maximum absolute generation difference:",
    comparison["difference_kWh"].abs().max()
)


# ---------------------------------------------------------
# 7. FINAL SUMMARY
# ---------------------------------------------------------

print("\n\n" + "=" * 75)
print("VALIDATION INSPECTION COMPLETE")
print("=" * 75)

print(
    "Review the year coverage, timestamp alignment, "
    "crop completeness, and DLI results before optimization."
)
