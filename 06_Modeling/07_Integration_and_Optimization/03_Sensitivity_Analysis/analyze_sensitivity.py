
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3] / "06_Modeling"

sensitivity = pd.read_csv(
    ROOT / "06_Economic_Model/outputs/economic_price_sensitivity.csv"
)

print("=" * 70)
print("CLEARGROWTH - ELECTRICITY PRICE SENSITIVITY")
print("=" * 70)

results = []

for price, group in sensitivity.groupby("electricity_rate_USD_per_kWh"):

    best = group.loc[group["total_savings_USD_2016_2025"].idxmax()]

    results.append({
        "Electricity Price ($/kWh)": price,
        "Best Scenario": best["scenario_id"],
        "10-Year Savings ($)": best["total_savings_USD_2016_2025"],
        "Average Annual Savings ($)": (
            best["total_savings_USD_2016_2025"] / 10
        )
    })

results_df = pd.DataFrame(results)

print("\n1. BEST CONFIGURATION AT EACH ELECTRICITY PRICE")
print(results_df.to_string(index=False))

print("\n2. TOP FIVE CONFIGURATIONS AT EACH PRICE")

for price, group in sensitivity.groupby("electricity_rate_USD_per_kWh"):

    print(f"\nElectricity price: ${price:.2f}/kWh")

    top = group.nlargest(5, "total_savings_USD_2016_2025")

    print(
        top[["scenario_id", "total_savings_USD_2016_2025"]]
        .to_string(index=False)
    )

output = (
    Path(__file__).resolve().parent / "outputs"
)
output.mkdir(parents=True, exist_ok=True)

results_df.to_csv(
    output / "price_sensitivity_summary.csv",
    index=False
)

print("\nSaved: price_sensitivity_summary.csv")
print("\nPRICE SENSITIVITY ANALYSIS COMPLETE")
