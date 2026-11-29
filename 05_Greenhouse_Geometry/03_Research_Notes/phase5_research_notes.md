# Phase 5 research and implementation notes

## Purpose
Phase 5 converts the fixed greenhouse dimensions into auditable roof areas and enumerates experimental PV coverage/placement cases. This is a geometry/configuration dataset, not a performance simulation.

## Inputs
The dimensions and technology optical/electrical specifications are project-provided inputs. OPV1: PCE 3.5%, APT 16.49%, AVT 17.79%. OPV2: PCE 3.0%, APT 22.94%, AVT 21.8%. APT and AVT are deliberately separate fields.

## Geometry summary
- Rise = 3.0 m; half-span = 3.0 m.
- Slope length = sqrt(18) = 4.242640687 m.
- Slope angle = 45°.
- North and south face areas = 50.911688245 m² each.
- Total sloped roof = 101.823376490 m².
- Floor = 72 m².

## Matrix structure
There are 17 rows: one common 0% baseline, plus 16 technology/coverage/arrangement cases (2 technologies × 4 nonzero coverages × 2 arrangements). Coverage is based on total sloped roof area. Distributed means equal split. South-priority fills the south-facing slope first.

## How Phase 5 feeds Phase 6
Use `complete_scenario_matrix.csv` as the configuration dimension table. Join each scenario to time-step or weather/solar simulation outputs using `scenario_id`. At each timestep, model roof-face irradiance separately (north/south), then apply coverage masks and technology-specific optical/electrical parameters. Compute transmitted PAR/DLI using APT-specific spectral treatment, and electrical output using PCE plus temperature/angle/spectral derates. Thermal and cooling calculations require a heat-balance model and greenhouse ventilation/control assumptions. Costs from Phase 4.4 should join by technology, PV area or rated capacity, and year. Do not use AVT as a substitute for APT, and do not interpret the geometry matrix as predicted electricity, DLI, temperature, or yield.

## Limitations
Gross roof area excludes structural members, panel gaps, mounting margins, ridge/eave details, openings, and maintenance access. These can be added as explicit geometry masks when design drawings become available. The 45° angle follows the supplied heights and width; no optimization of roof pitch is performed.
