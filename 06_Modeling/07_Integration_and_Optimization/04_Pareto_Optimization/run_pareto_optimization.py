
from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# 1. LOAD MASTER DATASET
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[3] / "06_Modeling"

INPUT_FILE = (
    ROOT
    / "07_Integration_and_Optimization"
    / "outputs"
    / "cleargrowth_master_dataset.csv"
)

OUTPUT_DIR = (
    ROOT
    / "07_Integration_and_Optimization"
    / "04_Pareto_Optimization"
    / "outputs"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("=" * 75)
print("CLEARGROWTH 2.0 - MULTI-OBJECTIVE PARETO OPTIMIZATION")
print("=" * 75)

# ---------------------------------------------------------
# 2. DEFINE OBJECTIVES
# ---------------------------------------------------------

# All objectives are converted so that HIGHER is better.
# Cooling demand is therefore multiplied by -1.

objectives = {
    "mean_DLI": 1,
    "mean_annual_DC_generation_kWh": 1,
    "mean_annual_cooling_electricity_kWh": -1
}

required_columns = [
    "scenario_id",
    *objectives.keys()
]

missing = [
    column for column in required_columns
    if column not in df.columns
]

if missing:
    raise ValueError(f"Missing required columns: {missing}")

if df["scenario_id"].duplicated().any():
    raise ValueError("Duplicate scenario IDs found.")

if df[required_columns].isnull().any().any():
    raise ValueError("Missing values found in optimization data.")

# Convert objectives to comparable direction.
performance = pd.DataFrame(index=df.index)

for column, direction in objectives.items():
    performance[column] = df[column] * direction

# ---------------------------------------------------------
# 3. PARETO DOMINANCE CALCULATION
# ---------------------------------------------------------

def is_dominated(index, values):
    """
    A scenario is dominated if another scenario:
    - performs at least as well in every objective
    - performs strictly better in at least one objective
    """

    candidate = values.loc[index]

    for other_index, other in values.iterrows():

        if other_index == index:
            continue

        at_least_as_good = (other >= candidate).all()
        strictly_better = (other > candidate).any()

        if at_least_as_good and strictly_better:
            return True

    return False


df["pareto_optimal"] = [
    not is_dominated(index, performance)
    for index in performance.index
]

# ---------------------------------------------------------
# 4. COUNT HOW MANY SCENARIOS DOMINATE EACH SCENARIO
# ---------------------------------------------------------

dominance_counts = []

for index, candidate in performance.iterrows():

    count = 0

    for other_index, other in performance.iterrows():

        if other_index == index:
            continue

        if (other >= candidate).all() and (other > candidate).any():
            count += 1

    dominance_counts.append(count)

df["number_of_scenarios_dominating"] = dominance_counts

# ---------------------------------------------------------
# 5. ADD ECONOMIC AND THERMAL COMPARISON METRICS
# ---------------------------------------------------------

comparison_columns = [
    "scenario_id",
    "technology",
    "coverage_pct",
    "arrangement",
    "mean_DLI",
    "mean_annual_DC_generation_kWh",
    "mean_annual_cooling_electricity_kWh",
    "mean_annual_savings_USD",
    "mean_annual_savings_pct",
    "mean_indoor_temperature_C",
    "maximum_indoor_temperature_C",
    "percentage_days_within_12_17",
    "pareto_optimal",
    "number_of_scenarios_dominating"
]

available_columns = [
    column for column in comparison_columns
    if column in df.columns
]

results = df[available_columns].copy()

# ---------------------------------------------------------
# 6. SAVE RESULTS
# ---------------------------------------------------------

all_output = OUTPUT_DIR / "pareto_all_scenarios.csv"
front_output = OUTPUT_DIR / "pareto_optimal_scenarios.csv"

results.to_csv(all_output, index=False)

pareto_front = results[
    results["pareto_optimal"]
].sort_values(
    "mean_annual_savings_USD",
    ascending=False
)

pareto_front.to_csv(front_output, index=False)

# ---------------------------------------------------------
# 7. DISPLAY RESULTS
# ---------------------------------------------------------

print(f"\nTotal scenarios analyzed: {len(df)}")

print(
    f"Pareto-optimal scenarios identified: "
    f"{len(pareto_front)}"
)

print("\nPARETO-OPTIMAL CONFIGURATIONS")
print("-" * 75)

display_columns = [
    "scenario_id",
    "mean_DLI",
    "mean_annual_DC_generation_kWh",
    "mean_annual_cooling_electricity_kWh",
    "mean_annual_savings_USD"
]

print(
    pareto_front[display_columns]
    .round(2)
    .to_string(index=False)
)

print("\nHIGHEST SAVINGS CONFIGURATION")

best_savings = results.loc[
    results["mean_annual_savings_USD"].idxmax()
]

print(best_savings.to_string())

print("\nHIGHEST CROP LIGHT CONFIGURATION")

best_light = results.loc[
    results["mean_DLI"].idxmax()
]

print(best_light.to_string())

print("\nHIGHEST ELECTRICITY GENERATION CONFIGURATION")

best_generation = results.loc[
    results["mean_annual_DC_generation_kWh"].idxmax()
]

print(best_generation.to_string())

print("\nFILES CREATED")
print(all_output)
print(front_output)

print("\nPARETO OPTIMIZATION COMPLETE")
