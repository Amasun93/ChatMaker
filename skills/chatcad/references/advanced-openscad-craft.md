# Advanced OpenSCAD Craft (Native 2021.01)

Use this craft guide when generating custom mechanical parts, ergonomic frames, flexure lattices, or multi-part fabrication assemblies in OpenSCAD without relying on external third-party libraries.

## 1. Five-Stage Modeling Workflow

1. **Parametric Specification**: Separate user-editable Customizer parameters at the top of the file using OpenSCAD group comments (`/* [Group Name] */`), explicit units in variable names (`wall_mm`, `clearance_mm`), and derived constants in a `/* [Hidden] */` block.
2. **Primary Structural Massing**: Build the load-bearing frame and bed contact (`Z = 0`) first. Verify overall bounding envelope fits the target printer bed (`<= 256 x 256 mm` typical desktop bed).
3. **Organic Shaping & Flexure Details**: Replace raw stacked boxes with `offset(r = ...)` rounded 2D profiles, `hull()` transitions between functional stations, and smooth corner fillets (`R >= 1.5–3.0 mm`). Keep boolean subtraction tools oversized by `>= 0.5 mm` (`eps = 0.05` or `cut_h = target_h + 1.0`) so Coplanar Z-fighting never occurs.
4. **Functional Interfaces**: Add positive retention geometry (captive pockets, pinch throats, guide rails, chamfered edges, strap bars) and run a `part = "preview" | "plate" | ...` render switch so assemblies and flat print layouts share one source of truth.
5. **Automated Manifold & Visual QA**: Run `openscad` export + `scripts/verify_stl_manifold.py` + multi-angle PNG inspection before claiming the model is print-ready.

## 2. Zero-External-Library Techniques (OpenSCAD 2021.01 Safe)

- **Clean rounded profiles**: Use `offset(r = r) offset(delta = -r)` on 2D polygons/unions to round internal and external corners cleanly before `linear_extrude`, avoiding fragile `minkowski()` speed penalties inside large loops.
- **Lofted ergonomic bridges**: Chain pairs of positioned thin profiles with `hull() { ...; ...; }` (`for (i = [0 : len(pts) - 2]) hull() { place(pts[i]); place(pts[i+1]); }`) to build smooth wrist arches, finger cuffs, or tapered handles without jagged steps.
- **Controlled `render(convexity = 6)`**: Wrap heavy boolean flexure lattices or perforated plates in `render()` when repeating them or subtracting hardware pockets so OpenSCAD preview (F5) and CGAL render stay fast and leak-free.
- **Strict boolean overlap**: Every `union()` sub-solid that is meant to fuse as one printable piece must overlap its neighbor by `>= 0.2–0.5 mm`—never rely on exact face-to-face kissing (`0.0 mm` gap), which often splits into disconnected shells on STL export.
- **Facet budget (`$fn`)**: Use `$fn = 36` to `48` for mounting bores and functional cylinders, `$fn = 64` for visible ergonomic curves, and lower `$fn` (`24–32`) inside repeated lattice arrays to keep CGAL compilation fast.

## 3. Code Organization & Print Part Selectors

Provide an explicit render mode parameter so users and slicers can inspect assembled geometry and export flat zero-support print beds from the same `.scad` file:

```openscad
/* [Output Mode] */
part_mode = "plate"; // [plate:Flat Printable Bed, single_body:Main Frame Only, hardware_kit:Sub-parts Only, assembly:3D Fit Preview]
```

Always assert in comments which mode produces the `Z = 0` printable STL versus the `assembly` visualization preview.
