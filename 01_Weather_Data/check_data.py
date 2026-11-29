
import pandas as pd

daily = pd.read_csv("daily_dublin_2016_2025.csv", skiprows=15)

hourly = pd.read_csv(
    "hourly_dublin_2016_2025.csv",
    skiprows=14,
    header=None,
    names=[
        "YEAR", "MO", "DY", "HR",
        "ALLSKY_SFC_SW_DWN", "T2M", "RH2M", "WS2M"
    ]
)

print("DAILY DATA")
print(daily.head())
print(daily.info())
print(daily.isnull().sum())

print("\nHOURLY DATA")
print(hourly.head())
print(hourly.info())
print(hourly.isnull().sum())

print("\n===== DATASET SUMMARY =====")

print("Daily rows:", len(daily))
print("Daily years:", daily["YEAR"].min(), "-", daily["YEAR"].max())

print("Hourly rows:", len(hourly))
print("Hourly years:", hourly["YEAR"].min(), "-", hourly["YEAR"].max())

print("\nHourly columns:")
print(hourly.columns.tolist())
