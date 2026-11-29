# ClearGrowth 2.0 — Phase 4: Electricity and Economic Research

## Purpose
Build a transparent, evidence-based estimate of whether different semi-transparent PV roof configurations can offset some greenhouse electricity use and what their costs might be.

## What is included
- `01_Electricity_Rates/electricity_rate_research_template.csv`: source tracker for current PG&E rates and time-of-use schedules.
- `02_Greenhouse_Energy_Consumption/equipment_energy_input_template.csv`: editable equipment load inventory. Input actual/defensible equipment wattage and schedules; do not treat blanks as zero.
- `03_Solar_Economics/pv_cost_benchmarks_reference.csv`: U.S. DOE/NLR 2025 Q1 PV-only benchmark context.
- `03_Solar_Economics/economic_model_inputs.csv`: model input register with status labels.
- `04_Installation_and_Maintenance/installation_maintenance_template.csv`: tracker for greenhouse-specific cost assumptions.

## Important research findings
1. PG&E publishes current and historic electric rates, including commercial/general service schedules. The current rate page identifies commercial schedules with effective dates; choose the appropriate schedule for the hypothetical greenhouse rather than assuming a residential rate.
2. PG&E's business time-of-use information describes peak hours as 4 p.m.–9 p.m. daily. Exact seasonal periods and prices depend on the selected plan.
3. PG&E lists multiple tariff schedules, including small general service, small general time-of-use, and agricultural schedules. Do not assume the project qualifies for an agricultural tariff.
4. The U.S. DOE/NLR 2025 Q1 PV-only benchmark reports:
   - Residential rooftop: $2.78/Wdc minimum sustainable price, $2.95/Wdc modeled market price, $34/kWdc-year O&M.
   - Commercial PV: $1.95/Wdc minimum sustainable price, $1.98/Wdc modeled market price, $40/kWdc-year O&M.
   - Utility-scale PV: $1.07/Wdc minimum sustainable price, $1.12/Wdc modeled market price, $20/kWdc-year O&M.
   These are standard PV reference benchmarks, not semi-transparent PV prices. The commercial benchmark describes a much larger system than our greenhouse, so it is not a direct quote or a ready-to-use project cost.

## Core calculations to build later
- Equipment energy: `annual_kWh = (power_W / 1000) * quantity * hours_per_day * operating_days_per_year`
- Electricity bill estimate: `cost = sum(hourly_or_period_kWh * applicable_import_rate)`
- PV energy: use the Phase 1 solar data and Phase 2 panel properties, corrected for roof orientation/tilt, conversion efficiency, temperature, and system losses.
- On-site energy offset: match PV generation and greenhouse demand at the same time interval. Annual generation minus annual demand is not enough to calculate savings if timing differs.
- Simple annual net benefit: avoided electricity purchases + export credits (if applicable) - annual O&M.
- Simple payback: upfront cost / annual net benefit. Only calculate when annual net benefit is positive; report as a rough metric, not a full investment appraisal.
- For a more complete model, calculate net present value with a justified discount rate and component replacement assumptions.

## Important modeling rules
- Leave rate and equipment values blank until sourced or justified. Blank means unknown, not zero.
- Do not invent equipment power ratings or hours of use.
- Do not assume that solar energy produced during the day offsets evening electricity use unless storage is modeled.
- Do not assume exports earn the same rate as avoided imports.
- Do not treat conventional silicon PV installation costs as the cost of semi-transparent OPV/TOPV. Use as a comparison benchmark only and make the uncertainty explicit.
- Do not claim the greenhouse will be profitable. The model should test whether it could be economical under stated assumptions.
- Keep the system boundary consistent: define greenhouse size, crop, equipment, panel area, and operating schedule before calculating costs.

## Recommended next actions
1. Confirm the modeled greenhouse dimensions and whether cooling is included.
2. Select a defensible PG&E tariff scenario; record the exact schedule and effective date.
3. Find equipment power ratings from manufacturer data sheets or published greenhouse studies.
4. Populate the energy-load template.
5. Collect semi-transparent PV cost evidence if available; otherwise model a transparent cost range and label it as an assumption.
6. Keep a source URL and access date for every numeric input.
