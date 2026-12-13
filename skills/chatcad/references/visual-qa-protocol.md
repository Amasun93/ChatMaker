# Visual & Manifold QA Protocol

Never declare a custom OpenSCAD model ready for slicing or fabrication from code inspection alone. Run both geometric verification and visual inspection after the final edit.

## 1. Headless OpenSCAD Export + Manifold Check

Export the target STL with `openscad` (or `openscad.com` on Windows) and watch stdout for `Simple: yes` and zero CGAL warnings:

```powershell
openscad -o output.stl -D 'part_mode="plate"' model.scad
python scripts/verify_stl_manifold.py output.stl --expected-components 1 --max-bed 256x256x250
```

Pass conditions:
- `is_manifold`: `true` (`open_edges == 0`, `non_manifold_edges == 0`, `degenerate_triangles == 0`).
- `connected_components`: matches intended print layout (`1` for a monolithic body; exact count of separated loose hardware parts for a kit plate). Unexpected `> 1` components on a single-body part indicates a zero-overlap seam or floating island.
- `min_z`: `0.00 mm` (within `<= 0.05 mm`), ensuring clean first-layer adhesion without floating or sunk bases.
- `bounds`: fits inside the target printer bed.

## 2. Multi-Angle Render Audit

Render at least 3 distinct PNG viewpoints via CLI (`--imgsize=1200,900 --projection=p --autocenter --viewall`) and visually inspect them:

1. **Isometric / Overview (`--camera=0,0,0,55,0,35,320`)**: Verify overall proportions, symmetrical alignment, lattice continuity, and part spacing.
2. **Low-Angle Side Profile (`--camera=0,0,0,82,0,90,260`)**: Verify `Z = 0` flat bed seating, total stacked height, overhang chamfers, and zero floating parts.
3. **Functional Detail Macro**: Zoom onto critical joints (snap fits, cord locks, dial wells, flexure hinges, fastener clearances) to check wall thickness, boolean clearance, and non-interference.

## 3. Iterative Fix Loop

If `verify_stl_manifold.py` reports open edges or extra components, or the rendered PNG shows Z-fighting, pinched walls, or floating parts, fix the root geometric overlap or tolerance in `.scad` and re-run both checks before reporting completion. Also see `verification.md` to keep `model_generated`, `file_opened`, and `physical_fit` strictly separated.
