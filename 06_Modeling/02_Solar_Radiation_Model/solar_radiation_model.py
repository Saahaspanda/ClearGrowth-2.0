
import pandas as pd
import numpy as np
import pvlib
from pathlib import Path

# =====================================================
# CLEARGROWTH 2.0
# MODEL 1: SOLAR RADIATION
# =====================================================

print("\nStarting ClearGrowth Solar Radiation Model...")

# 1. SETTINGS

LATITUDE = 37.7022
LONGITUDE = -121.9358

ROOF_TILT = 45
NORTH_AZIMUTH = 0
SOUTH_AZIMUTH = 180
ALBEDO = 0.20

PROJECT_ROOT = Path(__file__).resolve().parents[2]

WEATHER_FILE = (
    PROJECT_ROOT
    / "01_Weather_Data"
    / "hourly_dublin_2016_2025.csv"
)

OUTPUT_FOLDER = Path(__file__).parent / "outputs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# 2. LOAD WEATHER DATA

columns = [
    "YEAR", "MO", "DY", "HR",
    "ALLSKY_SFC_SW_DWN",
    "T2M", "RH2M", "WS2M"
]

weather = pd.read_csv(
    WEATHER_FILE,
    skiprows=14,
    header=None,
    names=columns
)

for column in columns:
    weather[column] = pd.to_numeric(
        weather[column], errors="coerce"
    )

weather = weather.replace(-999, np.nan)

weather = weather.dropna(
    subset=[
        "YEAR", "MO", "DY", "HR",
        "ALLSKY_SFC_SW_DWN"
    ]
).copy()


# 3. CREATE TIMESTAMPS

timestamps = (
    pd.to_datetime(
        dict(
            year=weather["YEAR"].astype(int),
            month=weather["MO"].astype(int),
            day=weather["DY"].astype(int)
        )
    )
    + pd.to_timedelta(weather["HR"], unit="h")
)

weather["timestamp"] = timestamps.dt.tz_localize("UTC")

weather = weather.set_index("timestamp").sort_index()

if weather.index.has_duplicates:
    raise ValueError("Duplicate timestamps detected.")

print("Weather records loaded:", len(weather))


# 4. PREPARE GHI

# NASA hourly ALLSKY_SFC_SW_DWN is Wh/m²
# for each one-hour interval.
#
# For a one-hour interval, its numerical value
# is equal to average irradiance in W/m².
#
# DO NOT multiply this value by 1000.

ghi = weather["ALLSKY_SFC_SW_DWN"].clip(lower=0)

midpoint_times = weather.index + pd.Timedelta(minutes=30)


# 5. SOLAR POSITION

solar_position = pvlib.solarposition.get_solarposition(
    time=midpoint_times,
    latitude=LATITUDE,
    longitude=LONGITUDE
)

solar_zenith = solar_position["zenith"].to_numpy()
solar_azimuth = solar_position["azimuth"].to_numpy()

print("Solar position calculated.")


# 6. ESTIMATE DIRECT AND DIFFUSE RADIATION

decomposition = pvlib.irradiance.erbs(
    ghi=ghi.to_numpy(),
    zenith=solar_zenith,
    datetime_or_doy=midpoint_times
)

dni = np.nan_to_num(
    decomposition["dni"],
    nan=0.0,
    posinf=0.0,
    neginf=0.0
)

dhi = np.nan_to_num(
    decomposition["dhi"],
    nan=0.0,
    posinf=0.0,
    neginf=0.0
)

dni = np.maximum(dni, 0)
dhi = np.maximum(dhi, 0)

dni_extra = pvlib.irradiance.get_extra_radiation(
    midpoint_times
).to_numpy()

print("Direct and diffuse radiation estimated.")


# 7. NORTH-FACING ROOF

north_poa = pvlib.irradiance.get_total_irradiance(
    surface_tilt=ROOF_TILT,
    surface_azimuth=NORTH_AZIMUTH,
    solar_zenith=solar_zenith,
    solar_azimuth=solar_azimuth,
    dni=dni,
    ghi=ghi.to_numpy(),
    dhi=dhi,
    dni_extra=dni_extra,
    albedo=ALBEDO,
    model="haydavies"
)

print("North-facing roof calculated.")


# 8. SOUTH-FACING ROOF

south_poa = pvlib.irradiance.get_total_irradiance(
    surface_tilt=ROOF_TILT,
    surface_azimuth=SOUTH_AZIMUTH,
    solar_zenith=solar_zenith,
    solar_azimuth=solar_azimuth,
    dni=dni,
    ghi=ghi.to_numpy(),
    dhi=dhi,
    dni_extra=dni_extra,
    albedo=ALBEDO,
    model="haydavies"
)

print("South-facing roof calculated.")


# 9. COMBINE RESULTS

results = pd.DataFrame(index=weather.index)

results["GHI_W_m2"] = ghi.to_numpy()
results["DNI_estimated_W_m2"] = dni
results["DHI_estimated_W_m2"] = dhi

results["solar_zenith"] = solar_zenith
results["solar_azimuth"] = solar_azimuth

results["north_POA_W_m2"] = np.asarray(
    north_poa["poa_global"]
)

results["south_POA_W_m2"] = np.asarray(
    south_poa["poa_global"]
)

results["north_direct_W_m2"] = np.asarray(
    north_poa["poa_direct"]
)

results["south_direct_W_m2"] = np.asarray(
    south_poa["poa_direct"]
)

results["north_diffuse_W_m2"] = np.asarray(
    north_poa["poa_diffuse"]
)

results["south_diffuse_W_m2"] = np.asarray(
    south_poa["poa_diffuse"]
)


# 10. CONVERT TO HOURLY ENERGY

# W/m² over one hour = Wh/m².
# Divide by 1000 to get kWh/m².

results["GHI_kWh_m2"] = results["GHI_W_m2"] / 1000

results["north_POA_kWh_m2"] = (
    results["north_POA_W_m2"] / 1000
)

results["south_POA_kWh_m2"] = (
    results["south_POA_W_m2"] / 1000
)


# 11. MONTHLY TOTALS

energy_columns = [
    "GHI_kWh_m2",
    "north_POA_kWh_m2",
    "south_POA_kWh_m2"
]

monthly = results[energy_columns].resample("MS").sum()


# 12. ANNUAL TOTALS

annual = results[energy_columns].resample("YS").sum()


# 13. SAVE FILES

results.to_csv(
    OUTPUT_FOLDER / "solar_radiation_hourly.csv",
    index_label="timestamp_utc"
)

monthly.to_csv(
    OUTPUT_FOLDER / "solar_radiation_monthly.csv",
    index_label="month"
)

annual.to_csv(
    OUTPUT_FOLDER / "solar_radiation_annual.csv",
    index_label="year"
)


# 14. DISPLAY RESULTS

print("\n========================================")
print("CLEARGROWTH SOLAR MODEL COMPLETE")
print("========================================")

print("\nHourly records:", len(results))

print("\nAnnual solar energy (kWh/m²):")
print(annual.round(2).to_string())

print("\nMonthly solar energy (first 12 months):")
print(monthly.head(12).round(2).to_string())

print("\nAverage annual GHI:")
print(round(annual["GHI_kWh_m2"].mean(), 2), "kWh/m²/year")

print("\nOutput folder:")
print(OUTPUT_FOLDER)

print("\nGenerated files:")
print("- solar_radiation_hourly.csv")
print("- solar_radiation_monthly.csv")
print("- solar_radiation_annual.csv")

print("\nModel execution finished.")
