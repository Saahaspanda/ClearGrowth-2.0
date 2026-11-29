
from pathlib import Path
from io import StringIO

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ClearGrowth | Interactive Optimizer",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
[data-testid="stMetric"] {
    background-color: #18212c;
    border: 1px solid #283747;
    padding: 16px;
    border-radius: 12px;
}
div[data-testid="stMetricValue"] {
    color: #66d9a5;
}
</style>
""", unsafe_allow_html=True)

st.title("🌱 CLEARGROWTH 2.0")
st.subheader("The Transparent Solar Roof Optimizer")

st.markdown(
    "Explore how semi-transparent photovoltaic roof designs "
    "influence crop-available light, electricity generation, "
    "cooling demand, and projected operating savings."
)


# =========================================================
# 2. LOAD PROJECT DATA
# =========================================================

ROOT = Path(__file__).resolve().parents[3]

DATA_FILE = (
    ROOT / "06_Modeling"
    / "07_Integration_and_Optimization"
    / "outputs"
    / "cleargrowth_master_dataset.csv"
)

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)

    required = [
        "scenario_id",
        "technology",
        "coverage_pct",
        "arrangement",
        "north_coverage",
        "south_coverage",
        "mean_DLI",
        "mean_annual_DC_generation_kWh",
        "mean_annual_cooling_electricity_kWh",
        "mean_annual_savings_USD",
        "mean_annual_savings_pct",
        "mean_indoor_temperature_C",
        "maximum_indoor_temperature_C",
        "percentage_days_within_12_17"
    ]

    missing = [c for c in required if c not in data.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return data


try:
    df = load_data()
except Exception as error:
    st.error(f"Could not load project data: {error}")
    st.stop()


baseline = df[df["technology"] == "Baseline"].iloc[0]
pv_data = df[df["technology"] != "Baseline"].copy()


# =========================================================
# 3. SIDEBAR CONFIGURATION
# =========================================================

st.sidebar.title("Roof Configuration")

technology = st.sidebar.selectbox(
    "PV technology",
    ["OPV1", "OPV2", "Baseline"]
)

if technology == "Baseline":

    scenario = baseline

else:

    technology_data = df[df["technology"] == technology]

    coverage_options = sorted(
        technology_data["coverage_pct"].unique()
    )

    coverage = st.sidebar.selectbox(
        "Total roof coverage",
        coverage_options
    )

    arrangement_options = sorted(
        technology_data[
            technology_data["coverage_pct"] == coverage
        ]["arrangement"].unique()
    )

    arrangement = st.sidebar.selectbox(
        "Panel arrangement",
        arrangement_options
    )

    selected = technology_data[
        (technology_data["coverage_pct"] == coverage)
        & (technology_data["arrangement"] == arrangement)
    ]

    if selected.empty:
        st.error("Configuration not found.")
        st.stop()

    scenario = selected.iloc[0]


# =========================================================
# 4. HEADER AND PERFORMANCE METRICS
# =========================================================

st.divider()

st.header("01 | Selected Configuration")

st.write(f"**Scenario:** `{scenario['scenario_id']}`")

if technology == "Baseline":
    st.info("Baseline greenhouse: no photovoltaic roof coverage.")
else:
    st.write(
        f"**Technology:** {technology}  |  "
        f"**Coverage:** {coverage}%  |  "
        f"**Arrangement:** {arrangement.replace('_', ' ').title()}"
    )

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Mean DLI",
    f"{scenario['mean_DLI']:.2f}",
    help="Mean daily crop-available light in mol/m²/day."
)

c2.metric(
    "Annual DC Generation",
    f"{scenario['mean_annual_DC_generation_kWh']:,.0f} kWh"
)

c3.metric(
    "Annual Cooling Electricity",
    f"{scenario['mean_annual_cooling_electricity_kWh']:,.0f} kWh"
)

c4.metric(
    "Projected Annual Savings",
    f"${scenario['mean_annual_savings_USD']:,.0f}",
    f"{scenario['mean_annual_savings_pct']:.1f}%"
)

c5, c6, c7 = st.columns(3)

c5.metric(
    "Mean Indoor Temperature",
    f"{scenario['mean_indoor_temperature_C']:.2f} °C"
)

c6.metric(
    "Maximum Modeled Temperature",
    f"{scenario['maximum_indoor_temperature_C']:.2f} °C"
)

c7.metric(
    "Days Within DLI 12–17",
    f"{scenario['percentage_days_within_12_17']:.1f}%"
)


# =========================================================
# 5. INTERACTIVE 3D GREENHOUSE ROOF
# =========================================================

st.divider()
st.header("02 | Interactive Greenhouse Roof")

st.markdown(
    """
    The modeled greenhouse has a 6 m width, 12 m length,
    1.5 m eaves, and a 4.5 m ridge.

    The highlighted strips represent photovoltaic coverage
    on the two roof faces.
    """
)


def coverage_fraction(value):

    value = float(value)

    if value > 1:
        value = value / 100

    return max(0, min(1, value))


def add_panel_strip(fig, x0, x1, south, color, showlegend):

    sign = -1 if south else 1

    xs = [x0, x1, x1, x0]
    ys = [0, 0, sign * 3, sign * 3]
    zs = [4.5, 4.5, 1.5, 1.5]

    fig.add_trace(
        go.Mesh3d(
            x=xs,
            y=ys,
            z=zs,
            i=[0, 0],
            j=[1, 2],
            k=[2, 3],
            color=color,
            opacity=0.95,
            name="PV panels",
            legendgroup="pv",
            showlegend=showlegend,
            hoverinfo="skip"
        )
    )


def create_roof(scenario):

    fig = go.Figure()

    # Roof faces
    for south in [False, True]:

        sign = -1 if south else 1

        fig.add_trace(
            go.Mesh3d(
                x=[0, 12, 12, 0],
                y=[0, 0, sign * 3, sign * 3],
                z=[4.5, 4.5, 1.5, 1.5],
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color="#8795a5",
                opacity=0.25,
                name="Roof surface",
                showlegend=(not south),
                hoverinfo="skip"
            )
        )

    # Convert modeled face coverage to fractions
    north_fraction = coverage_fraction(
        scenario["north_coverage"]
    )

    south_fraction = coverage_fraction(
        scenario["south_coverage"]
    )

    technology_name = scenario["technology"]

    if technology_name == "OPV1":
        panel_color = "#19a7ce"
    elif technology_name == "OPV2":
        panel_color = "#a78bfa"
    else:
        panel_color = "#19a7ce"

    # Draw strips across each roof face.
    # This is a schematic representation of area coverage,
    # not a construction-ready panel layout.

    strips = 12

    for south, fraction in [
        (False, north_fraction),
        (True, south_fraction)
    ]:

        strip_width = 12 * fraction / strips

        if fraction <= 0:
            continue

        for i in range(strips):

            center = (i + 0.5) * 12 / strips

            x0 = center - strip_width / 2
            x1 = center + strip_width / 2

            add_panel_strip(
                fig,
                x0,
                x1,
                south,
                panel_color,
                showlegend=(i == 0 and not south)
            )

    fig.update_layout(
        title="A-frame greenhouse roof | 3D schematic",
        height=560,
        scene=dict(
            xaxis_title="Length (m)",
            yaxis_title="North / South (m)",
            zaxis_title="Height (m)",
            aspectmode="data",
            camera=dict(
                eye=dict(x=1.5, y=1.6, z=1.1)
            )
        ),
        margin=dict(l=0, r=0, t=50, b=0)
    )

    return fig


roof_fig = create_roof(scenario)

st.plotly_chart(roof_fig, use_container_width=True)

north_fraction = coverage_fraction(scenario["north_coverage"])
south_fraction = coverage_fraction(scenario["south_coverage"])

n1, n2 = st.columns(2)

n1.metric("North Roof PV Coverage", f"{north_fraction * 100:.1f}%")
n2.metric("South Roof PV Coverage", f"{south_fraction * 100:.1f}%")

st.caption(
    "Roof visualization is a schematic representation of modeled "
    "coverage. It does not specify exact panel dimensions or mounting."
)


# =========================================================
# 6. OPV1 VS OPV2 COMPARISON
# =========================================================

st.divider()
st.header("03 | OPV Technology Comparison")

comparison_coverage = st.selectbox(
    "Choose coverage for technology comparison",
    [20, 40, 60, 80],
    index=1
)

comparison_arrangement = st.selectbox(
    "Choose arrangement for comparison",
    ["distributed", "south_priority"],
    format_func=lambda x: x.replace("_", " ").title()
)

comparison = df[
    (df["coverage_pct"] == comparison_coverage)
    & (df["arrangement"] == comparison_arrangement)
    & (df["technology"].isin(["OPV1", "OPV2"]))
].copy()

if len(comparison) == 2:

    comparison_metrics = [
        "mean_DLI",
        "mean_annual_DC_generation_kWh",
        "mean_annual_cooling_electricity_kWh",
        "mean_annual_savings_USD"
    ]

    comparison_labels = {
        "mean_DLI": "Mean DLI",
        "mean_annual_DC_generation_kWh": "Annual DC Generation",
        "mean_annual_cooling_electricity_kWh": "Cooling Electricity",
        "mean_annual_savings_USD": "Annual Savings"
    }

    for metric in comparison_metrics:

        chart = px.bar(
            comparison,
            x="technology",
            y=metric,
            color="technology",
            text_auto=".2f",
            title=comparison_labels[metric]
        )

        chart.update_layout(height=330)

        st.plotly_chart(chart, use_container_width=True)

    st.dataframe(
        comparison[
            [
                "technology",
                "mean_DLI",
                "mean_annual_DC_generation_kWh",
                "mean_annual_cooling_electricity_kWh",
                "mean_annual_savings_USD"
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("Could not find both technology configurations.")


# =========================================================
# 7. RECOMMENDATIONS BY PRIORITY
# =========================================================

st.divider()
st.header("04 | Configuration Recommendations")

st.markdown(
    """
    Different greenhouse operators may have different priorities.
    Explore the configuration that best matches each objective.
    """
)

crop_threshold = st.slider(
    "Minimum mean DLI for the balanced recommendation",
    min_value=12.0,
    max_value=25.0,
    value=17.0,
    step=0.5,
    help="An adjustable screening threshold, not a universal crop requirement."
)

# Highest crop light among PV configurations
best_light = pv_data.loc[pv_data["mean_DLI"].idxmax()]

# Highest DC generation
best_energy = pv_data.loc[
    pv_data["mean_annual_DC_generation_kWh"].idxmax()
]

# Highest savings
best_savings = pv_data.loc[
    pv_data["mean_annual_savings_USD"].idxmax()
]

# Highest savings while satisfying selected DLI threshold
eligible = pv_data[
    pv_data["mean_DLI"] >= crop_threshold
]

if not eligible.empty:
    best_balanced = eligible.loc[
        eligible["mean_annual_savings_USD"].idxmax()
    ]
    balanced_note = (
        f"Meets the selected DLI threshold of "
        f"{crop_threshold:.1f} mol/m²/day."
    )
else:
    best_balanced = best_light
    balanced_note = (
        "No PV configuration meets the selected DLI threshold. "
        "Showing the highest-light PV configuration instead."
    )


recommendations = [
    (
        "Prioritize crop light",
        best_light,
        "Highest mean DLI among PV configurations."
    ),
    (
        "Prioritize electricity",
        best_energy,
        "Highest annual DC generation."
    ),
    (
        "Balance light and savings",
        best_balanced,
        balanced_note
    ),
    (
        "Prioritize projected savings",
        best_savings,
        "Highest projected annual electricity savings."
    )
]

for title, row, note in recommendations:

    with st.container(border=True):

        st.subheader(title)

        a, b, c = st.columns(3)

        a.metric("Configuration", row["scenario_id"])
        b.metric("Mean DLI", f"{row['mean_DLI']:.2f}")
        c.metric(
            "Annual Savings",
            f"${row['mean_annual_savings_USD']:,.0f}"
        )

        st.caption(note)


# =========================================================
# 8. ALL CONFIGURATIONS - TRADE-OFF VISUALIZATION
# =========================================================

st.divider()
st.header("05 | Agricultural-Energy Trade-off")

fig = px.scatter(
    df,
    x="mean_DLI",
    y="mean_annual_DC_generation_kWh",
    color="technology",
    symbol="arrangement",
    size="mean_annual_savings_USD",
    hover_name="scenario_id",
    hover_data=[
        "coverage_pct",
        "mean_annual_savings_USD",
        "mean_annual_cooling_electricity_kWh"
    ],
    title="Crop Light vs Electricity Generation"
)

fig.add_trace(
    go.Scatter(
        x=[scenario["mean_DLI"]],
        y=[scenario["mean_annual_DC_generation_kWh"]],
        mode="markers",
        marker=dict(
            size=22,
            color="red",
            symbol="star",
            line=dict(width=2, color="white")
        ),
        name="Selected configuration"
    )
)

fig.update_layout(
    xaxis_title="Mean DLI (mol/m²/day)",
    yaxis_title="Mean Annual DC Generation (kWh/year)",
    height=550
)

st.plotly_chart(fig, use_container_width=True)


# =========================================================
# 9. ECONOMIC PERFORMANCE
# =========================================================

st.divider()
st.header("06 | Projected Economic Performance")

economic_data = df.sort_values(
    "mean_annual_savings_USD",
    ascending=True
)

fig2 = px.bar(
    economic_data,
    x="mean_annual_savings_USD",
    y="scenario_id",
    orientation="h",
    color="technology",
    title="Projected Annual Savings by Configuration",
    labels={
        "mean_annual_savings_USD": "Annual Savings (USD)",
        "scenario_id": "Configuration"
    }
)

fig2.update_layout(height=650)

st.plotly_chart(fig2, use_container_width=True)


# =========================================================
# 10. DOWNLOADABLE RESEARCH REPORT
# =========================================================

st.divider()
st.header("07 | Export Results")

report = f"""
CLEARGROWTH 2.0
THE TRANSPARENT SOLAR ROOF OPTIMIZER

SELECTED CONFIGURATION
----------------------
Scenario: {scenario['scenario_id']}
Technology: {scenario['technology']}
Coverage: {scenario['coverage_pct']}%
Arrangement: {scenario['arrangement']}

MODELED PERFORMANCE
-------------------
Mean DLI: {scenario['mean_DLI']:.3f} mol/m2/day
Annual DC generation: {scenario['mean_annual_DC_generation_kWh']:.2f} kWh
Annual cooling electricity: {scenario['mean_annual_cooling_electricity_kWh']:.2f} kWh
Annual projected savings: ${scenario['mean_annual_savings_USD']:.2f}
Projected savings percentage: {scenario['mean_annual_savings_pct']:.2f}%
Mean indoor temperature: {scenario['mean_indoor_temperature_C']:.2f} C
Maximum modeled temperature: {scenario['maximum_indoor_temperature_C']:.2f} C

TECHNOLOGY COMPARISON
---------------------
{comparison.to_string(index=False) if len(comparison) else "No comparison available."}

MODEL SCOPE AND LIMITATIONS
---------------------------
Weather inputs use NASA POWER gridded data for Dublin, California.
Crop light and photovoltaic performance are modeled estimates.
Thermal outputs come from a simplified greenhouse model.
Savings represent modeled cooling-related electricity costs.
DC generation is not the same as usable AC electricity.
No physical greenhouse or photovoltaic panel experiment
has been conducted as part of this simulation.

ClearGrowth 2.0 | Simulation-based research | 2016-2025 inputs
"""

csv_data = df.to_csv(index=False)

download1, download2 = st.columns(2)

with download1:
    st.download_button(
        "Download Research Report",
        data=report,
        file_name="ClearGrowth_Configuration_Report.txt",
        mime="text/plain",
        use_container_width=True
    )

with download2:
    st.download_button(
        "Download All Scenario Data",
        data=csv_data,
        file_name="ClearGrowth_All_Scenarios.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# 11. RESEARCH LIMITATIONS
# =========================================================

st.divider()
st.header("08 | Research Limitations")

st.markdown("""
- NASA POWER provides gridded modeled weather data, not on-site measurements.
- Broadband solar radiation and photosynthetically active radiation are different.
- Average visible transmittance is not equivalent to PAR transmittance.
- The thermal model uses simplified greenhouse heat-transfer assumptions.
- Economic savings represent cooling-related electricity costs, not total
  greenhouse operating profit.
- Installation, maintenance, inverter losses, and export revenue are excluded.
- Crop-specific responses cannot be established from DLI alone.
- The roof visualization is illustrative, not an engineering construction plan.
""")

st.caption(
    "ClearGrowth 2.0 | Data Science Research Project"
)
