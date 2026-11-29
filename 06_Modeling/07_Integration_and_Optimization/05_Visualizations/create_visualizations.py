
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# PATHS
# ---------------------------------------------------------

BASE = Path(__file__).resolve().parents[3] / "06_Modeling"

DATA_FILE = (
    BASE
    / "07_Integration_and_Optimization"
    / "outputs"
    / "cleargrowth_master_dataset.csv"
)

OUTPUT = (
    BASE
    / "07_Integration_and_Optimization"
    / "05_Visualizations"
    / "outputs"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# ---------------------------------------------------------
# 1. CROP LIGHT VS ELECTRICITY GENERATION
# ---------------------------------------------------------

plt.figure(figsize=(11, 7))

for technology in df["technology"].unique():

    subset = df[df["technology"] == technology]

    plt.scatter(
        subset["mean_DLI"],
        subset["mean_annual_DC_generation_kWh"],
        label=technology,
        s=90
    )

for _, row in df.iterrows():

    plt.annotate(
        row["scenario_id"].replace("_", " "),
        (
            row["mean_DLI"],
            row["mean_annual_DC_generation_kWh"]
        ),
        fontsize=7,
        xytext=(4, 4),
        textcoords="offset points"
    )

plt.xlabel("Mean Daily Light Integral (mol/m²/day)")
plt.ylabel("Mean Annual DC Generation (kWh/year)")
plt.title("Crop Light vs Solar Electricity Generation")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT / "01_crop_light_vs_generation.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# 2. ANNUAL SAVINGS BY CONFIGURATION
# ---------------------------------------------------------

ordered = df.sort_values("mean_annual_savings_USD")

plt.figure(figsize=(12, 8))

plt.barh(
    ordered["scenario_id"],
    ordered["mean_annual_savings_USD"]
)

plt.xlabel("Mean Annual Projected Savings (USD)")
plt.ylabel("Configuration")
plt.title("Projected Annual Electricity Savings by Configuration")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT / "02_annual_savings.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# 3. COVERAGE VS CROP LIGHT
# ---------------------------------------------------------

plt.figure(figsize=(10, 7))

for technology in ["OPV1", "OPV2"]:

    for arrangement in ["distributed", "south_priority"]:

        subset = df[
            (df["technology"] == technology)
            & (df["arrangement"] == arrangement)
        ].sort_values("coverage_pct")

        if not subset.empty:

            plt.plot(
                subset["coverage_pct"],
                subset["mean_DLI"],
                marker="o",
                label=f"{technology} - {arrangement}"
            )

baseline = df[df["technology"] == "Baseline"]

if not baseline.empty:
    plt.axhline(
        baseline["mean_DLI"].iloc[0],
        linestyle="--",
        label="Baseline DLI"
    )

plt.xlabel("PV Roof Coverage (%)")
plt.ylabel("Mean DLI (mol/m²/day)")
plt.title("Effect of PV Coverage on Crop-Available Light")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT / "03_coverage_vs_DLI.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# 4. COVERAGE VS COOLING ELECTRICITY
# ---------------------------------------------------------

plt.figure(figsize=(10, 7))

for technology in ["OPV1", "OPV2"]:

    for arrangement in ["distributed", "south_priority"]:

        subset = df[
            (df["technology"] == technology)
            & (df["arrangement"] == arrangement)
        ].sort_values("coverage_pct")

        if not subset.empty:

            plt.plot(
                subset["coverage_pct"],
                subset["mean_annual_cooling_electricity_kWh"],
                marker="o",
                label=f"{technology} - {arrangement}"
            )

plt.xlabel("PV Roof Coverage (%)")
plt.ylabel("Mean Annual Cooling Electricity (kWh/year)")
plt.title("Effect of PV Coverage on Cooling Electricity Demand")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT / "04_coverage_vs_cooling.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# 5. EXPORT VISUALIZATION DATA
# ---------------------------------------------------------

df.sort_values(
    "mean_annual_savings_USD",
    ascending=False
).to_csv(
    OUTPUT / "visualization_data.csv",
    index=False
)

print("=" * 65)
print("CLEARGROWTH VISUALIZATIONS COMPLETE")
print("=" * 65)

for file in sorted(OUTPUT.iterdir()):
    print(file.name)

print("\nAll figures saved at 300 DPI.")
