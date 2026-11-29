# ClearGrowth 2.0 — Phase 4.4: Installation and Maintenance Economics

**Research cut-off/access date:** 2026-11-27  
**Currency:** USD. Reported benchmark values retain their source price year; scenario inputs are labeled 2026 nominal planning assumptions.  
**System context:** 6 m × 12 m A-frame greenhouse, Dublin, California; semi-transparent OPV roof coverage. OPV1 PCE 3.5%, APT 16.49%, AVT 17.79%; OPV2 PCE 3.0%, APT 22.94%, AVT 21.8%. APT and AVT are distinct.

## Executive finding
No reliable public commercial installed-price dataset or supplier quote was identified for the specific semi-transparent OPV technologies in the project brief. Therefore, this phase does **not** claim a market installation price for OPV1 or OPV2. It creates an auditable cost taxonomy, records relevant conventional-PV benchmarks strictly as context, and supplies transparent low/base/high planning inputs where the project must run sensitivity analysis. Product price, mounting, structural engineering, inverter/controller, electrical BOS, permitting and inspection remain quote-dependent unknowns.

## Installation economics

### What can be reported
- DOE's 2025Q1 benchmark reports PV-only commercial PV (250 kWdc) at $1.95/Wdc minimum sustainable price (MSP) and $1.98/Wdc modeled market price (MMP), and $40/kWdc-year O&M, in 2024 USD. The DOE cost model separates module, inverter, structural BOS, electrical BOS, fieldwork, office work and other developer costs. This is a conventional commercial PV reference, not OPV greenhouse pricing. Sources S1–S2.
- NREL's 2025 Annual Technology Baseline gives a 2024 commercial PV system CAPEX estimate of $1.66/Wdc. This is also conventional PV context only (S10).
- NREL's FY22 benchmark excerpt reports $17.92/kWdc-year for commercial roof-mounted PV O&M in 2020 USD. This is a modeled conventional-PV benchmark, not a greenhouse OPV rate (S3).

### How to structure the greenhouse quote
Obtain separate quotes for: (1) OPV laminate/module supply and encapsulation; (2) installation labor and roof mounting; (3) structural review/reinforcement and wind/uplift checks; (4) waterproofing/flashing and interface details; (5) DC wiring/connectors/combiner/disconnects/grounding/protection; (6) inverter or DC controller/MPPT and monitoring; (7) permits, electrical inspection and utility interconnection; (8) commissioning, documentation and contingency. DOE PVSCM cost categories provide a useful accounting framework, but the greenhouse roof interface and OPV electrical characteristics require a custom design.

The A-frame has two sloped faces and maintenance access may be more difficult than a ground-mounted system. Roof penetrations, greenhouse glazing/polycarbonate compatibility, condensation, water ingress, wind loads, thermal movement, shading from framing, and safe access must be assessed by the designer/installer. Do not assume conventional rooftop racking is compatible with the greenhouse envelope.

## Maintenance and useful life

### OPV-specific evidence
A 2024 outdoor study of a large-area building-integrated OPV module in tropical Singapore observed >14% STC power degradation after 4.5 years; soiling typically reduced current output by 5–10% after several months. The study observed a multi-stage degradation trajectory and concluded that 5+ years of outdoor service was achievable for that tested module. It is valuable direct OPV evidence but is one module/system in a tropical climate, not OPV1/OPV2 product validation or a warranty (S6).

A 2024 UV study tested a small 10.8 cm² OPV module and reported a UV half-lifetime around 1,300 h under accelerated exposure; it emphasized optimizing encapsulation and series resistance. This is laboratory evidence and must not be converted into calendar years (S7). A 2024 review emphasizes that OPV stability remains a commercialization challenge (S8).

### Practical maintenance work package
- Visual roof/laminate inspection: cracks, delamination, edge seals, discoloration, water ingress, loose attachments and shading/soiling.
- Cleaning: use manufacturer-approved water, tools and detergents; avoid abrasive methods and pressure that can damage encapsulation or seals. Track before/after power and optical transmission where possible.
- Electrical: qualified-person inspection of connectors, cable insulation, strain relief, junctions, grounding/bonding, disconnects, overcurrent protection and controller/inverter alarms.
- Monitoring: compare normalized output against irradiance/temperature expectations; log string-level faults and outages.
- Roof interface: inspect flashing, sealants, fasteners and any greenhouse cladding damage.
- Component maintenance: follow inverter/controller maker's filter, fan, firmware and replacement instructions.

DOE FEMP notes repair costs depend on region, system size, array type and access difficulty (S5). A greenhouse roof's access/safety constraints can therefore make a simple $/kW conventional O&M transfer misleading.

## OPV1-like versus OPV2-like maintenance
The supplied specifications alone do not support a reliable difference in cleaning frequency, degradation rate, service life or maintenance cost. OPV1 has higher PCE (3.5% vs 3.0%) and lower APT/AVT; OPV2 has higher APT and AVT. Those are performance/optical differences, not durability data. Different active-layer chemistry, encapsulation, barrier films, edge seals, substrate, module construction and warranty could dominate lifetime. Until supplier data exist, apply the same maintenance and lifetime scenarios to both technologies, then test technology-specific durability only when supported by product-specific evidence.

## Scenario assumptions (not market prices)
The CSVs contain transparent sensitivities:
- Labor rate: $50/$75/$100 per hour (2026 USD, fully burdened planning assumptions).
- Cleaning: 2/4/6 events per year; 1/2/4 crew-hours per event.
- OPV module replacement timing: 5/10/15 years. The 5-year conservative sensitivity is informed by limited outdoor OPV evidence, not a failure prediction. 10- and 15-year cases are unverified upside sensitivities.
- Inverter replacement: 15 years as an illustrative conventional-PV lifecycle assumption; verify against selected inverter warranty and service life.
- Module purchase price, mounting, structural work, electrical BOS, controller/inverter and permits are intentionally blank/TBD until quotes and system design are available.

The labor and cleaning values are model inputs selected to create a transparent sensitivity envelope; they are not asserted to be local market rates. Replace with written Dublin-area quotes before presenting an investment-grade estimate.

## Recommended Phase 6 approach
1. Keep module product cost as a parameter `C_module_USD_per_Wdc` and do not populate from crystalline-silicon module prices.
2. Keep installation categories separate: labor, mounting/roof interface, structural engineering, electrical BOS, inverter/controller, permits/inspection, commissioning.
3. Use the DOE/NREL conventional PV benchmarks only as external context and reasonableness checks; do not multiply their $/W values by OPV nameplate capacity and label the result OPV CAPEX.
4. Use the maintenance low/base/high assumptions as sensitivity inputs, with a clearly labeled conventional PV O&M reference case. For OPV-specific base-case lifetime, use a conservative 5-year replacement scenario as a stress test, and show 10/15-year alternatives separately rather than presenting them as proven.
5. Model degradation as an uncertain time-varying function. Do not impose the Singapore paper's observed curve directly on OPV1/OPV2; use it to justify sensitivity and monitoring.
6. Add a risk/uncertainty register and update costs when supplier quotations, greenhouse structural drawings, electrical design, warranty documents and local permitting requirements become available.

## Sources and applicability
See `sources.txt` and source IDs in the CSVs. All reported price values retain price year. The DOE 2025Q1 benchmarks are in 2024 USD; NREL's commercial rooftop O&M reference is in 2020 USD; modeled planning inputs are in 2026 nominal USD. No OPV-specific price has been fabricated.
