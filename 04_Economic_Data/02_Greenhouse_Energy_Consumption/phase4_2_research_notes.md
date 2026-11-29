# ClearGrowth 2.0 — Phase 4.2: Greenhouse electricity consumption

## Purpose
Estimate the electricity needed to operate the modeled A-frame lettuce greenhouse in Dublin, California. Keep equipment energy separate from thermal loads: the thermal model must first determine whether active cooling is needed.

## Published evidence collected
### 1) Measured comparison of cooling systems (Moreno-Teruel et al., 2022)
A spring–summer study in three multi-span tomato greenhouses in Almeria, Spain compared:
- Natural ventilation only: 0.06 kWh/m² reported electrical consumption
- Fog system + natural ventilation: 1.38 kWh/m²
- Pad-fan system + natural ventilation: 4.66 kWh/m²

The authors report that active cooling increased electricity and water use; the energy/water costs were not offset by a representative improvement in photosynthetic activity or production in that experiment. These figures are measured study-period values for tomato greenhouses in Spain. They are reference points, NOT annual Dublin lettuce energy-use estimates.

### 2) Ventilation benchmark summarized in a review
A review reports approximately 9.7 kWh/m² of fan-motor electricity from March to October for a 500 m² greenhouse in southwestern Greece. This is a different climate, facility, and operating period, so do not combine it directly with the Almeria values or label it as an annual value.

### 3) Design guidance
UMass Extension explains that natural ventilation uses wind and thermal buoyancy, while fan ventilation uses powered exhaust fans. Its guidance emphasizes proper sizing and staged/thermostatic controls. This supports modeling separate passive and fan-assisted scenarios rather than assuming continuous fan operation.

## Files
- `published_greenhouse_electricity_benchmarks.csv`: literature values and context.
- `equipment_energy_input_template.csv`: editable equipment-level model input table.
- `greenhouse_energy_scenarios.csv`: three alternative operating scenarios.

## Calculations
For each powered device:
`annual_energy_kWh = (rated_power_W / 1000) × quantity × hours_per_day × days_per_year`

If operation changes by month or hour, calculate energy separately for each period rather than using one annual average.

To normalize a measured study value to a hypothetical greenhouse area:
`scenario_energy_kWh = published_kWh_per_m2 × modeled_floor_area_m2`
Only use this as a clearly labeled rough scenario comparison when the study period and greenhouse context are disclosed. It is not a site-specific prediction.

## Recommended modeling decision
Carry three scenarios forward:
A. Passive / naturally ventilated — no mechanical cooling assumed.
B. Fan ventilated — thermostatically controlled exhaust or circulation fans.
C. Evaporative cooled — fans plus fog or pad-fan cooling, included as a higher-energy sensitivity scenario only if the heat model justifies it.

Do not select a final cooling system yet. The weather data and greenhouse thermal model should determine when indoor temperatures could exceed the lettuce target and whether passive ventilation is sufficient.

## Important limitations
- The cited measured study is for tomatoes in Almeria, not lettuce in Dublin.
- The 0.06, 1.38 and 4.66 kWh/m² values are reported for that study period, not established annual values.
- The 9.7 kWh/m² value covers March–October and comes from a different greenhouse in Greece.
- Do not average these benchmarks together.
- Do not fill equipment wattage or hours with guesses. Use manufacturer specifications, a documented study, or explicitly labeled sensitivity assumptions.
- Avoid assuming mechanical air conditioning is required. In a greenhouse, natural ventilation and evaporative cooling may be more appropriate; the thermal model must justify the choice.
- Pump electricity depends on pump power, flow, head, and run time. Keep irrigation water volume separate from electrical energy.

## Sources
1. Moreno-Teruel, M. A. et al. (2022). The Influence of Different Cooling Systems on the Microclimate, Photosynthetic Activity and Yield of a Tomato Crops in Mediterranean Greenhouses. Agronomy, 12(2), 524.
   https://doi.org/10.3390/agronomy12020524
2. Energy and Water Related Parameters in Tomato and Cucumber Greenhouse Crops in Semiarid Mediterranean Regions. A Review, Part I: Increasing Energy Efficiency. Horticulturae, 7(12), 521 (2021).
   https://doi.org/10.3390/horticulturae7120521
3. UMass Extension. Ventilation for Greenhouses.
   https://www.umass.edu/agriculture-food-environment/greenhouse-floriculture/fact-sheets/ventilation-for-greenhouses
4. Baxevanou, C. et al. (2023). Design and Optimization of a Hybrid Solar–Wind Power Generation System for Greenhouses. Horticulturae, 9(2), 181.
   https://doi.org/10.3390/horticulturae9020181
