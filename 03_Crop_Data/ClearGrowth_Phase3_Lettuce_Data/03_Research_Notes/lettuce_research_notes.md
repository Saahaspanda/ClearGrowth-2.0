# ClearGrowth 2.0 — Phase 3: Lettuce and crop-light research

## Objective
Establish a defensible crop-light reference for the modeled lettuce greenhouse. The primary light metric is daily light integral (DLI), based on photosynthetic photon flux density (PPFD) in the conventional PAR wavelength band (400–700 nm).

## Main model reference
Virginia Cooperative Extension's DLI guide lists 12–17 mol m-2 day-1 as a suggested average DLI range for lettuce. Use this as the main reference band. A central value of 15 mol m-2 day-1 may be used for a simple comparison line, but it is a project-selected midpoint, not a separate biological threshold.

## Supporting low-light reference
A 2019 indoor red-leaf lettuce study suggests a minimum DLI of 6.5 mol m-2 day-1, with 9.7 mol m-2 day-1 preferable for improved growth and quality. This is a different context and should be shown as a separate lower-light reference, not merged into the main 12–17 range.

## Temperature context
A University of Kentucky controlled-environment hydroponic lettuce guide gives approximately 24°C daytime and 18°C nighttime as growing-environment references, and notes heat-related bolting risk. These are useful context for thermal analysis but should not be treated as exact universal limits. Cultivar and duration of exposure matter.

## Definitions
- PAR: conventionally 400–700 nm.
- PPFD: instantaneous PAR photon flux density, micromol m-2 s-1.
- DLI: total PAR photons received per unit area over one day, mol m-2 day-1.

For hourly mean PPFD:
DLI = sum(PPFD_hourly × 3600) / 1,000,000

For irregular time intervals:
DLI = sum(PPFD_i × interval_seconds_i) / 1,000,000

## Critical link to ClearGrowth's panel model
The panel data must supply PAR/spectral transmittance, not just average visible transmittance. The model should estimate DLI at the crop canopy, not simply multiply outdoor DLI by a panel's AVT. Greenhouse glazing, frame shadows, roof slope/orientation, panel coverage and spectral selectivity also affect crop light.

NASA POWER's ALLSKY_SFC_SW_DWN is broadband solar energy in kWh/m², not PPFD or DLI. A documented conversion or a spectral irradiance method is needed before deriving DLI from the weather data. Do not quietly apply a generic constant without recording its source and uncertainty.

## Deliverables
- `lettuce_requirements.csv`: structured crop target/reference data.
- `light_metrics.csv`: metric definitions and DLI conversion.
- `lettuce_sources.txt`: source register.
- This research note.

## Phase 3 status
Initial literature-based crop reference dataset is assembled. Before the final model, verify cultivar/production context with a chosen lettuce variety and choose a documented solar-radiation-to-PAR conversion approach. A later sensitivity analysis should test the 12–17 DLI range rather than relying on one threshold.
