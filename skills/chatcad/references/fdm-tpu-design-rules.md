# FDM & Flexible Filament (TPU) Design Rules

Apply these printability and tolerance defaults when authoring custom OpenSCAD structures intended for desktop FDM printers (0.4 mm nozzle, 0.20 mm standard layer height).

## 1. Wall Thickness & Perimeter Alignment

- Design vertical walls as exact multiples of the nozzle width (`0.4 mm`): `0.8 mm` (2 perimeters, minimum flexible membrane), `1.2 mm` (3 perimeters, standard living hinge / clip), `1.6 mm` (4 perimeters, light housing), `2.0–2.4 mm` (5–6 perimeters, structural load-bearing frame).
- Avoid odd fractions like `1.0 mm` or `1.3 mm` that force thin internal gap-fill passes, slowing prints and causing vibration or weak layer bonding.
- For precision thin walls on Bambu Lab 0.4 mm nozzles (default outer-wall line width `0.42 mm`), prefer multiples of `0.42 mm` (`0.84 mm`, `1.26 mm`) to avoid micro-gaps and fragmented gap-fill.
- Align critical Z-axis feature heights to exact multiples of the target layer height (`0.20 mm` for 0.4 mm nozzles; for large parts that may also be printed with a 0.6 mm nozzle at `0.24 mm` layers, use common multiples like `1.2 mm` or `2.4 mm`). Do not blindly drop to `0.16 mm` when it cannot evenly divide the part's key Z dimensions.
- Keep base plates flat on `Z = 0` with `minZ == 0` and avoid unanchored floating islands (`z_min > 0` without a bridge or pedestal).

## 2. Support-Free Overhangs, Holes & Chamfers

- **45-degree rule**: Self-supporting overhangs should stay `<= 45 deg` from vertical (`>= 45 deg` from the build plate). For cantilevered ledges longer than `2 mm`, add a `45 deg` chamfer underneath.
- **Teardrop horizontal holes**: Horizontal round holes (`> 4 mm` diameter) droop at the crown when printed sideways. Replace or cap the top arch with a `45 deg` pointed teardrop apex (`polyhedron` / extruded `polygon`) to keep clean clearance without supports.
- **Elephant-foot & skin-contact chamfers**: Add `0.4–0.6 mm` `45 deg` bottom/edge chamfers where parts touch the build plate or human skin (`>= 0.5 mm` bevels prevent sharp 90-degree print edges from chafing).
- **Short flat bridges**: Keep unsupported horizontal bridges `<= 15 mm` for rigid filaments (`<= 8 mm` for TPU); prefer staggered double-hole paths or tapered slots over wide flat roofs in flexible filaments.
- **Single-nozzle AMS flat support plane**: When using dissimilar-material zero-gap support interfaces (PLA <-> PETG, `Top Z = 0 mm`), design supported overhang planes to share the same Z height whenever practical so a single-nozzle AMS printer only performs 1–2 filament swaps with minimal purge waste.
- **Seam hiding & surface finish**: Place split-shell mating seams along Z-axis vertical sides so they blend into layer lines rather than exposing them on top XY faces; hide unavoidable normal supports on fastener-occluded or interior faces; align infill/toolpath angles parallel to the part's longest shell edge when slicing. For matte layer-hiding finishes that must preserve tight assembly tolerances, prefer CF/GF-filled filaments (hardened-steel nozzle only; avoid `Fuzzy Skin` on mating surfaces).

## 3. Material-Specific Clearances (0.4 mm Nozzle)

| Joint / Fit Type | PLA / PETG Clearance | TPU 90A / 95A Clearance | Notes |
| --- | --- | --- | --- |
| Tight press fit / insert pocket | `0.10–0.15 mm` | `-0.10 to +0.05 mm` | TPU compresses; slight interference holds inserts |
| Snug sliding / snap tab | `0.20–0.25 mm` | `0.30–0.40 mm` | Account for TPU stringing and elastic swell |
| Free-running track / shuttle | `0.30–0.40 mm` | `0.45–0.60 mm` | Add side-wall guide rails so soft parts cannot twist |
| Printed strap / cord slot | `cord + 0.3 mm` | `pinch throat = 0.45–0.60 * cord_d` | Flexible elastic cords neck down ~25% under tension |

## 4. Four Reliability Rules for Single-Material TPU (90A / 95A)

1. **No unsupported open hooks for stretched cords**: Flexible elastic cords thin down when pulled and pop out of simple open keyholes. Use a figure-8 double-hole weave or a keyhole whose entry throat is `0.45–0.60x` the relaxed cord diameter leading into a seated bore.
2. **Symmetrical / dual lateral hinges over single thin center hinges**: A single narrow hinge under a central load twists, fatigues at the root, and interferes with routed straps. Split bend zones into twin lateral hinges flanking the load centerline with generous fillet radii (`R >= 2.0 mm`) at both roots.
3. **Guided tracks for pulled shuttles**: A wide slider pulled by a single central tether over open lattice cells will yaw and snag. Ride sliders on solid continuous tracks (`>= 0.45 mm` side clearance) or use captive guide lips.
4. **Minimizing stringing & travel defects**: Group multi-part TPU plates tightly (`4–8 mm` spacing) and keep thin bridges short so the print head minimizes long oozing retraction moves across open gaps.
