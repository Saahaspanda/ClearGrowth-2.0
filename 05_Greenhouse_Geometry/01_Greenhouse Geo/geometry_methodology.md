# Greenhouse geometry methodology — Phase 5

## Fixed geometry
A-frame greenhouse, 6 m wide × 12 m long; eave height 1.5 m; ridge height 4.5 m; ridge runs east–west. The north and south roof slopes are treated as planar and symmetric. Dimensions are project inputs, not measurements from a constructed greenhouse.

## Calculations
- Roof rise: `4.5 - 1.5 = 3.0 m`
- Half-span: `6 / 2 = 3.0 m`
- Slope length: `sqrt(3.0^2 + 3.0^2) = 4.242640687 m`
- Roof angle from horizontal: `atan(3.0 / 3.0) = 45.00°`
- Each roof face: `12 × 4.242640687 = 50.911688245 m²`
- Total sloped roof: `2 × 50.911688245 = 101.823376491 m²`
- Floor area: `6 × 12 = 72.000 m²`

North-facing and south-facing areas are equal because the ridge is centered and the cross-section is symmetric. The specified east–west ridge orientation determines which slopes face north and south; it does not change their areas.

## Scope and limitations
Areas are gross planar roof areas. No deductions are made for framing, gutters, eaves, vents, access lanes, panel gaps, edge setbacks, or mounting hardware. The model assumes PV coverage percentage is measured against total sloped roof area. Geometry alone cannot predict incident solar radiation, PAR/DLI, electrical yield, greenhouse temperature, cooling load, or crop growth; those require weather, optical, electrical, thermal, and crop-response models.
