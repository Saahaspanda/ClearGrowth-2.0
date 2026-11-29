
from pathlib import Path
import pandas as pd

# Project root: automatically finds the ClearGrowth_2.0 folder
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODELING_ROOT = PROJECT_ROOT / "06_Modeling"

print("=" * 75)
print("CLEARGROWTH 2.0 - MODEL OUTPUT INSPECTION")
print("=" * 75)

if not MODELING_ROOT.exists():
    raise FileNotFoundError(
        f"Modeling folder not found: {MODELING_ROOT}"
    )

csv_files = sorted(MODELING_ROOT.rglob("*.csv"))

if not csv_files:
    print("No CSV files found.")
    raise SystemExit

for file in csv_files:
    # Ignore this inspection folder's own outputs, if any
    if "07_Integration_and_Optimization" in file.parts:
        continue

    try:
        df = pd.read_csv(file, nrows=5)

        print("\n" + "-" * 75)
        print(f"FILE: {file.relative_to(PROJECT_ROOT)}")
        print(f"COLUMNS: {list(df.columns)}")

        # Read the complete file only to report its row count
        full_df = pd.read_csv(file)
        print(f"ROWS: {len(full_df)}")

        possible_keys = [
            col for col in df.columns
            if any(word in col.lower() for word in [
                "scenario", "timestamp", "date", "time",
                "year", "coverage", "arrangement", "technology"
            ])
        ]

        print(f"POSSIBLE JOIN / IDENTIFICATION COLUMNS: {possible_keys}")

        if "scenario_id" in full_df.columns:
            print(
                "SCENARIOS:",
                full_df["scenario_id"].dropna().unique().tolist()
            )

    except Exception as error:
        print(f"Could not inspect file: {error}")

print("\n" + "=" * 75)
print("INSPECTION COMPLETE")
print("=" * 75)
