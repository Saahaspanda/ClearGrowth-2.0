# ClearGrowth 2.0
### The Transparent Solar Roof Optimizer

**Exploring how transparent solar technology could help balance renewable energy generation and sustainable greenhouse agriculture.**

[**Explore the Interactive Dashboard →**](https://cleargrowth-optimizer.streamlit.app/)

---

## 1. About the Project

Greenhouses create controlled environments for growing crops, but maintaining the right conditions can require a significant amount of electricity. At the same time, greenhouse roofs receive large amounts of sunlight that could potentially be used to generate renewable energy.

This led us to explore a question: What if greenhouse roofs could do both?

ClearGrowth 2.0 investigates how semi-transparent organic photovoltaic (OPV) panels could be incorporated into greenhouse roofs to generate electricity while still allowing enough light through for crops to grow.

Using environmental datasets, Python-based modeling, and multi-objective optimization, we developed a system to compare different solar coverage percentages and roof arrangements. Our goal is to understand the trade-offs between crop lighting, electricity generation, cooling demand, and projected operating costs.

## 2. Research Question

For a modeled A-frame greenhouse in Dublin, California, how do the percentage and spatial arrangement of semi-transparent photovoltaic roof coverage affect excess solar radiation management, crop-available photosynthetically active radiation (PAR), electricity generation, and projected operating costs, and which configuration provides the best balance among these factors?

## 3. Why Lettuce?

We chose lettuce as our reference crop because focusing on one crop allows for more consistent comparisons.

Different crops have different lighting requirements, optimal Daily Light Integral (DLI) ranges, and environmental needs. Including several crops would introduce additional variables and assumptions that could make the results harder to interpret.

By focusing on lettuce, we can better isolate how changes in photovoltaic roof coverage affect the amount of light available for crop growth. Our framework could be expanded to other crops in future research.

## 4. Research Design

Our project uses a modeled A-frame greenhouse based in Dublin, California.

| Parameter | Value |
|---|---:|
| Greenhouse width | 6 m |
| Greenhouse length | 12 m |
| Eave height | 1.5 m |
| Ridge height | 4.5 m |
| Roof orientation | East-West ridge |
| Total roof area | 101.82 m² |
| Floor area | 72 m² |

We evaluated 17 configurations:

- One baseline greenhouse without photovoltaic coverage.
- Two research-based OPV technology profiles.
- Four roof coverage levels: 20%, 40%, 60%, and 80%.
- Two panel arrangements: distributed and south-priority.

The distributed arrangement divides photovoltaic coverage across both roof faces, while the south-priority arrangement places coverage on the south-facing roof first.

This setup allows us to compare how both the amount and placement of solar panels influence greenhouse performance.

## 5. Data Sources

ClearGrowth combines environmental data with published research on photovoltaic technology, crop-light requirements, and greenhouse energy consumption.

**Environmental Data**
- NASA POWER hourly and daily weather datasets.
- Dublin, California.
- 2016–2025 study period.
- Solar radiation, temperature, humidity, precipitation, and wind speed.

**Photovoltaic Research**
- Published research on semi-transparent organic photovoltaic technologies.
- Power conversion efficiency (PCE).
- Average visible transmittance (AVT).
- Average PAR transmittance (APT).

**Crop Research**
- Published lettuce lighting requirements.
- Photosynthetically Active Radiation (PAR).
- Daily Light Integral (DLI).

**Economic Research**
- Electricity pricing assumptions.
- Greenhouse cooling energy requirements.
- Estimated photovoltaic electricity generation.
- Projected cooling-related electricity savings.

## 6. Modeling Methodology

We built a series of connected Python models, with each one focusing on a different part of the greenhouse system.

1. **Solar Radiation Model:** Estimates the solar radiation reaching the greenhouse roof and photovoltaic surfaces.
2. **Crop Light Model:** Estimates how much photosynthetically active radiation passes through the roof and reaches the lettuce.
3. **Electricity Generation Model:** Calculates estimated photovoltaic electricity generation under different roof configurations.
4. **Thermal Model:** Estimates indoor greenhouse temperatures and cooling requirements.
5. **Economic Model:** Evaluates electricity consumption, grid imports, and projected cooling-related cost savings.
6. **Integration and Optimization:** Combines the outputs from the individual models, evaluates trade-offs, and identifies Pareto-optimal configurations.

The models are connected so that changes in roof coverage and arrangement can be examined across several aspects of greenhouse performance.

## 7. Multi-Objective Optimization

One of the main challenges in this project is that improving one outcome can negatively affect another.

For example, increasing photovoltaic coverage can generate more electricity, but it can also reduce the amount of light reaching the crops.

To examine these trade-offs, we used Pareto optimization with three objectives:

- Maximize crop-available light (DLI).
- Maximize annual photovoltaic electricity generation.
- Minimize annual cooling electricity demand.

A configuration is considered Pareto-optimal if no other evaluated configuration performs at least as well across all three objectives while performing strictly better in at least one.

This approach helps us identify different possible compromises instead of assuming that one configuration is automatically the best.

## 8. Interactive Dashboard

We also developed an interactive dashboard so that people can explore the model results rather than just read about them.

**[Launch the ClearGrowth Dashboard](https://cleargrowth-optimizer.streamlit.app/)**

The dashboard allows users to:

- Select between OPV technology profiles.
- Change photovoltaic roof coverage.
- Compare distributed and south-priority arrangements.
- Explore crop-light availability.
- Examine estimated electricity generation and cooling demand.
- View projected cooling-related electricity savings.
- Compare configurations through interactive visualizations.
- Explore the Pareto optimization results.

The dashboard was built using Streamlit, Plotly, and Pandas.

## 9. Key Findings

Our results show a clear trade-off between crop-available light and photovoltaic electricity generation.

Across the modeled configurations:

- Increasing photovoltaic coverage generally increases estimated electricity generation.
- Greater coverage reduces the amount of PAR reaching the greenhouse.
- Panel placement influences both electricity generation and crop-light availability.
- Changes in roof coverage also affect modeled indoor temperatures and cooling demand.
- The south-priority arrangement generally produces more electricity than the distributed arrangement at the same coverage level in the evaluated scenarios.

Our Pareto analysis also showed that the evaluated configurations represent different trade-offs. No single configuration dominated all the others across the three optimization objectives.

These findings suggest that greenhouse solar design should consider agricultural and energy requirements together rather than maximizing electricity generation alone.

## 10. Limitations

Although our models provide a way to investigate these relationships, there are limitations to what the results can establish.

- NASA POWER provides gridded environmental estimates rather than measurements collected directly at the greenhouse site.
- PAR transmission is estimated using documented modeling assumptions.
- The OPV technology profiles are based on published research. We did not physically test the panels.
- The thermal model simplifies real greenhouse heat transfer, ventilation, and other environmental factors.
- Electricity prices and several cooling assumptions are inputs to the economic model and may differ from actual operating conditions.
- Economic results estimate cooling-related electricity costs, not total greenhouse profitability.
- Our project does not include physical crop-growth experiments or directly measure actual lettuce yield.

For these reasons, the results should be interpreted as modeled estimates rather than proof of how a physical greenhouse would perform.

## 11. Future Work

There are several ways we could develop this project further.

- Test model predictions against measurements from a physical greenhouse.
- Incorporate additional crop types with their own lighting requirements.
- Improve the thermal model using more detailed ventilation and heat-transfer assumptions.
- Evaluate additional photovoltaic technologies.
- Compare results across different climates and geographic locations.
- Improve installation, maintenance, and long-term economic estimates.
- Investigate whether the modeled configurations can be translated into a practical greenhouse design.

## 12. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Model development and analysis |
| Pandas | Data processing |
| NumPy | Numerical computations |
| Matplotlib | Data visualization |
| Plotly | Interactive visualizations |
| Streamlit | Interactive dashboard |
| CSV datasets | Environmental and research data storage |

## 13. Project Structure

```text
ClearGrowth_2.0/
│
├── 01_Weather_Data/
├── 02_Panel_Data/
├── 03_Crop_Data/
├── 04_Economic_Data/
├── 05_Greenhouse_Geometry/
│
├── 06_Modeling/
│   ├── 02_Solar_Radiation_Model/
│   ├── 03_Crop_Light_Model/
│   ├── 04_Electricity_Model/
│   ├── 05_Thermal_Model/
│   ├── 06_Economic_Model/
│   └── 07_Integration_and_Optimization/
│       ├── 01_Integration/
│       ├── 02_Validation/
│       ├── 03_Sensitivity_Analysis/
│       ├── 04_Pareto_Optimization/
│       ├── 05_Visualizations/
│       └── 06_Interactive_Optimizer/
│
├── requirements.txt
└── README.md
```

## 14. AI Use Statement

AI tools were used during parts of the development of ClearGrowth 2.0 as supplementary learning and development resources.

We used them to help understand unfamiliar programming concepts, troubleshoot Python errors, explore possible approaches to modeling, and improve the organization and presentation of project documentation.

However, AI was not a substitute for our research process. We were responsible for developing the research question, selecting the project direction, working with the datasets, running the models, reviewing the outputs, and interpreting the results.

The final assumptions, methods, findings, and conclusions are presented as our research work. AI-assisted suggestions and code were reviewed and tested as part of the development process.

## 15. Acknowledgments

This project builds on publicly available environmental datasets and published research on semi-transparent photovoltaics, greenhouse energy systems, and crop-light requirements.

We would like to acknowledge the researchers and organizations whose work made the development of this project possible.

---

**ClearGrowth 2.0**

*Data Science · Renewable Energy · Sustainable Agriculture*

[Explore the Interactive Dashboard](https://cleargrowth-optimizer.streamlit.app/)
