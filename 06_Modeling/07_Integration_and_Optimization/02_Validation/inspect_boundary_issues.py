
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3] / "06_Modeling"


def load(path):
    return pd.read_csv(ROOT / path)


print("=" * 70)
print("CLEARGROWTH - BOUNDARY ISSUE INSPECTION")
print("=" * 70)


# 1. SOLAR YEAR COLUMN
print("\n1. SOLAR ANNUAL FILE")

solar = load("02_Solar_Radiation_Model/outputs/solar_radiation_annual.csv")

print("Columns:", solar.columns.tolist())
print(solar.head(3).to_string(index=False))


# 2. ELECTRICITY AND THERMAL BOUNDARY YEARS
annual_files = {
    "Electricity": "04_Electricity_Model/outputs/electricity_annual.csv",
    "Thermal": "05_Thermal_Model/outputs/thermal_annual.csv",
    "Economic": "06_Economic_Model/outputs/economic_annual.csv"
}

for name, path in annual_files.items():

    df = load(path)

    print(f"\n\n2. {name.upper()} ANNUAL BOUNDARIES")
    print("Columns:", df.columns.tolist())

    year_col = next(
        (c for c in ["local_year", "year", "YEAR"] if c in df.columns),
        None
    )

    if year_col:
        years = pd.to_numeric(df[year_col], errors="coerce")

        boundary = df[years.isin([2015, 2025])]

        print(boundary.to_string(index=False))


# 3. HOURLY TIMESTAMP BOUNDARIES
print("\n\n3. ELECTRICITY HOURLY BOUNDARIES")

hourly = load("04_Electricity_Model/outputs/electricity_hourly.csv")

print("Columns:", hourly.columns.tolist())

time_cols = [
    c for c in ["timestamp_utc", "timestamp_local", "local_year"]
    if c in hourly.columns
]

print("\nFirst 12 records:")
print(hourly[time_cols].head(12).to_string(index=False))

print("\nLast 12 records:")
print(hourly[time_cols].tail(12).to_string(index=False))


# 4. INCOMPLETE CROP DAYS
print("\n\n4. INCOMPLETE CROP DAILY RECORDS")

daily = load("03_Crop_Light_Model/outputs/crop_light_daily.csv")

print("Columns:", daily.columns.tolist())

if "hours_in_day" in daily.columns:

    incomplete = daily[daily["hours_in_day"] != 24]

    print("\nIncomplete records:")
    print(incomplete.to_string(index=False))

else:
    print("No hours_in_day column found. Inspecting first rows:")
    print(daily.head().to_string(index=False))


print("\n\nINSPECTION FINISHED")
