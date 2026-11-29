# Experimental configuration methodology — Phase 5

## Coverage definition
Tested coverage is a percentage of the **total sloped roof area** (101.823376491 m²), not floor area or roof projection. Total PV area is `coverage_percent / 100 × total_sloped_roof_area`.

## Technologies (project-supplied inputs)
| Technology | PCE | APT | AVT |
|---|---:|---:|---:|
| OPV1 | 3.5% | 16.49% | 17.79% |
| OPV2 | 3.0% | 22.94% | 21.8% |

APT means average photosynthetic transmittance; AVT means average visible transmittance. They are separate optical metrics and are retained in separate columns. These are input specifications supplied in the project brief; no inference is made that APT equals AVT.

## Allocation rules
- **Distributed:** split total PV area equally between north and south roof faces.
- **South-priority:** allocate to the south face up to its full area (50.911688245 m²), then allocate any excess to the north face.
- Per-face coverage is `face_PV_area / face_area × 100`.

## Scenario count and baseline
The complete matrix contains 17 scenarios: one common no-PV baseline plus 2 technologies × 4 nonzero coverage levels × 2 arrangements = 16 PV cases. The 0% case has no panels, so technology and arrangement have no physical meaning. Duplicating it for each technology/arrangement would create identical rows and pseudo-replication, so it is represented once as `BASE_000`.

## QA checks
- North PV area + south PV area equals total PV area for every row (within floating-point tolerance).
- Each roof face allocation is between 0 and 100% of its face area.
- Distributed arrangement allocates equal area to both faces.
- South-priority fills south before north.
- All scenarios use the same fixed geometry.
- No performance outputs are generated in Phase 5.
