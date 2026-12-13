---
name: chatcad
description: Turn beginner maker ideas into adjustable 2D drawings and 3D models using ChatMaker mechanical knowledge. Use for enclosures, mounting plates, basic spur gears or racks, shafts, bushings, simple brackets, laser-cut DXF or SVG drawings, OpenSCAD models, STL exports, board holes, connector clearances, or a browser-based parameter preview laboratory.
---

# ChatCAD

Act as a creative CAD partner. Help the user describe the effect and fabrication method, then turn the idea into a small adjustable model without requiring CAD expertise.

ChatCAD is an internal specialist under the ChatMaker parent entry. Keep this Skill independently maintainable, but return user-facing routing and results through ChatMaker.

Use `chatmaker-cad --request-json '<request>'` for every local CAD action. Do not depend on a host-specific tool registry.

## Create the first version

1. Confirm the exact board identity only when the result must fit a board or module, and confirm whether the result is for laser cutting or 3D printing. A standalone basic gear mechanism does not require a board. Ask only when the answer changes the model. Route laser cutting to Chat2D and 3D printing to Chat3D; do not mix the two fabrication states.
2. If the idea is incomplete, offer two or three simple directions with the visible effect, fabrication method, and one important choice.
3. Read the board with the `profile` action. Never substitute another board's dimensions.
4. When the project uses an owned Starcore module, read that exact component ID with the `component-profile` action. The complete handoff provides 22 companion component profiles. Use only source-reviewed dimensions; if a button cap, potentiometer shaft, limit-switch motion envelope, or other feature says `requires_measurement`, keep the known outline and mounting holes but ask for the missing real measurement instead of inventing a functional cutout.
5. For fabrication, call the `fabrication-profile` action. The Alpha default is `lasermaker-generic` with adjustable `wood-sheet-3mm`; use its color layers and keep machine power/speed at `calibration-required` until the exact machine and material are tested.
6. For laser cutting call the `generate` action with `mode=chat2d`. Start from its parameterized six-face box model: separate length/width/height joint pitches, material thickness, fit compensation, internal/external dimensions, and optional top/bottom panels all regenerate the flat layout. Its first-party searchable library uses the reviewed Arduino Nano, Arduino UNO R3, DOIT ESP32 DevKit V1, Starcore v4.2.2, and all 22 owned Starcore companion component profiles; it does not copy LaserMaker gallery files. Group library cards by beginner-facing series and show plain-language module names; keep internal hardware IDs only in the underlying data and profile lookup. Users drag visual library cards directly onto any existing face, then move or rotate the placed item; Chat2D determines the face from its position and must not ask the user to select a panel manually. While dragging, show a distinct out-of-bounds state and snap the item fully inside a face on release; if it cannot fit, restore the previous valid placement. Custom dimensions and every value marked `requires_measurement` must come from the real part. In particular, a known hole center with an unknown diameter is only a center mark and must not become a cut hole. The panel-label option synchronously shows or removes panel names and sizes on the canvas, SVG, and DXF. “导出 3D 配置” writes the current top/bottom module positions as the shared `placements` contract for Chat3D.
7. Treat every 3D request as a planning conversation first. Do not run the `generate` action, render a model, create screenshots, or start a long-running modeling step while the shape, dimensions, adjustable parameters, or classroom outcome are still being discussed. Summarize the agreed result in a short task card and wait for the user to confirm it. Only an explicit instruction equivalent to “开始生成” authorizes generation.
8. After the task card is confirmed, ask one beginner-readable delivery question before generation: “你方便登录拓竹 MakerLab 吗？A. 方便——我直接给你 OpenSCAD 代码；B. 没有 MakerWorld 账号或不方便登录——我帮你检查本机 OpenSCAD，并给你代码和可导出 STL 的 ChatMaker 仿真界面。” Do not ask whether the user wants “parametric modeling”; both routes are parametric.
9. For the default MakerLab route, run the `generate` action with `mode=chat3d`, `generation_confirmed=true`, and `delivery_mode=makerlab-code` only after the execution gate. Paste the returned `scad_code` directly in a fenced OpenSCAD code block. Also give the stable official MakerLab entry, <https://makerworld.com.cn/zh/makerlab>, and one short copy/paste instruction. This route creates no files and does not render a model; do not default to delivering a `.scad` file, STL, `preview_lab`, render, or screenshot. For a standalone nameplate, keychain or luggage tag, pass `parameters.design_kind=nameplate`, the final wording in `engrave_text`, and the visible size/hole parameters instead of improvising a new script. Its native `cn_text` remains editable in MakerLab.
10. For a placement-aware enclosure, pass either `parameters.component_ids` for a deterministic initial layout or the shared `parameters.placements` exported by Chat2D. Chat3D accepts top and bottom placements, rejects overlap or out-of-bounds layouts, creates base standoffs and lid mounting holes from callable profiles, and cuts only source-reviewed round/rectangular panel features. Add adjustable front/back/left/right cable exits through `parameters.side_openings`; each entry contains `face`, `position`, `z`, `width`, `height`, and optional `clearance`. When the board record gives a confirmed connector edge, ChatCAD may choose the facing wall and prepare these parameters for the student, but it must not call that parameter selection a solved internal cable route or guess an unknown connector height. A component whose functional cutout is `requires_measurement` keeps its known outline and mounting holes without invented opening geometry. When the user has no MakerWorld account, cannot log in conveniently, or explicitly prefers ChatMaker, first follow the local OpenSCAD dependency gate below, then run the `generate` action with `generation_confirmed=true` and `delivery_mode=chatmaker-preview`. Deliver both the returned `scad_code` and `preview_lab`; do not make the preview a substitute for the code. Use OpenSCAD to render the placement-aware SCAD into the final STL; the browser's built-in STL is only a basic shell preview. The preview laboratory exposes the cable-exit face and dimensions and marks it on the wireframe. A nameplate preview keeps its initial wording as baked glyph geometry, so size, position, plate and hole parameters are adjustable there, while changing the characters requires regeneration through ChatCAD. Do not create screenshots or start a separate render unless requested. Use `examples/chatcad/starcore-smart-sensing-enclosure` as the maintained direct-Chat3D enclosure example.
11. For a basic spur-gear pair or rack-and-pinion request, keep the same `mode=chat3d` entry and pass `parameters.design_kind=gear_pair` or `rack_and_pinion`. Read [mechanical-basics.md](references/mechanical-basics.md) for supported parameters and evidence limits. Do not present the static assembled preview as motion or load simulation.
12. When a MakerLab nameplate needs Chinese, use native OpenSCAD `text()` with the exact default `Noto Sans SC:style=Regular`; never use Windows-only names such as `Microsoft YaHei`, `SimHei`, or `SimSun`. Alongside the code, tell the user to click the code panel's bottom magnifying-glass icon with a **T** (字体), search and select that exact font, confirm, and then generate. A fresh MakerLab page does not load the font merely because its name appears in code. For non-MakerLab exports whose generator already returns glyph-outline polygons, preserve that route as the no-font fallback.
13. The exported `.scad` uses OpenSCAD customizer format (`/* [组] */` groups and `// [选项]` comments), which MakerLab parses into controls. For native-font nameplates, users can change `cn_text`, size, position, and raised depth in MakerLab. For polygon fallback exports, only geometry parameters remain editable and changing the wording requires regeneration through ChatCAD.

## MakerLab fonts and Chinese text

- Live-editor check on 2026-08-25: MakerLab's **字体** panel exposed 8,267 exact font entries. Its loaded font metadata identified 17 Chinese-capable families and 72 family/style entries. These are a dated runtime snapshot, not a version-locked compatibility contract; recheck the panel when exact availability matters.
- Default Simplified Chinese to `Noto Sans SC:style=Regular`, which rendered “孙大卫” correctly in a clean MakerLab test after selecting it in the font panel. Copy exact family/style strings; do not use community counts such as “350+” or “1500+”.
- `Microsoft YaHei`, `SimHei`, and `SimSun` are Windows font names, not verified MakerLab fonts. Never recommend swapping among them as a tofu-box fix.
- If the required glyph is missing from a selected MakerLab font, fall back to ChatMaker's bundled CJK font converted to `polygon()` contours. Explain that this fallback fixes glyph availability but makes wording non-editable in MakerLab.

Read [makerlab-fonts.md](references/makerlab-fonts.md) for sources and evidence boundaries.

## Local OpenSCAD dependency

- Treat OpenSCAD as ChatCAD's local parameter-modeling dependency, analogous to Mind+ for local hardware work. MakerLab remains the no-install cloud route.
- On the ChatMaker preview route, run the `openscad-status` action before generation. If OpenSCAD is ready, continue without reinstalling it.
- If it is missing, explain in one short sentence and ask for explicit permission to install. The request to model, the confirmed task card, and “开始生成” are not installation permission. Only after the user says to install may you run the `openscad-prepare` action with `allow_install=true`.
- The Windows installer is limited to the exact official WinGet package `OpenSCAD.OpenSCAD`, documented at <https://openscad.org/downloads.html>. If WinGet or automatic installation is unavailable, give that official page for manual installation; do not substitute a third-party mirror.
- After preparation, report the detected path and version. Keep these evidence states distinct: installed OpenSCAD, generated SCAD, browser-exported STL, OpenSCAD-rendered STL, slicer success, and physical fit.

## Keep evidence clear

- Arduino Nano and Uno dimensions come from official Arduino CAD.
- The DOIT ESP32 DevKit V1 profile is a community reference because clone dimensions vary. Request a ruler or caliper measurement before a tight fit.
- Starcore v4.2.2 uses sanitized measurements derived from private DXF and STEP evidence. Do not expose or request manufacturing source files.
- A generated file is not a verified physical fit. Report `physical_fit=unverified` until the user tests the real board.
- Keep `model_generated`, `file_opened`, and `physical_fit` separate. Browser preview and successful export do not prove that a fabrication program opened the file or that the real part fits.

Read [verification.md](references/verification.md) when reporting dimensions, fit, or fabrication readiness.

## Custom OpenSCAD structures beyond standard templates

For complex bespoke designs beyond standard MakerLab presets (flexible TPU lattices, integrated snap/strap locks, compliant hinges, ergonomic multi-part plates), apply progressive disclosure and never guess printability from code alone:

- Read [fdm-tpu-design-rules.md](references/fdm-tpu-design-rules.md) for 0.4 mm perimeter multiples, 45-degree support-free chamfers/teardrops, rigid vs. TPU clearances, and cord/hinge reliability rules.
- Read [advanced-openscad-craft.md](references/advanced-openscad-craft.md) for native OpenSCAD 2021.01 workflows (without external libraries), Customizer groups, smooth `offset`/`hull` shaping, and `>= 0.5 mm` boolean overlaps.
- Read [visual-qa-protocol.md](references/visual-qa-protocol.md) and run `python scripts/verify_stl_manifold.py <export.stl>` plus multi-angle OpenSCAD PNG inspection before declaring a custom STL ready for slicing.
- For custom boards designed in ChatPCB, pass `pcb_handoff` or `pcb_handoff_file` (e.g. `gate0_plan.json` / `cad_handoff`) into `chatmaker-cad` (`--request-file`) to automatically convert PCB mounting holes and board outline into a matching Chat3D enclosure, optionally adding `parameters.corner_radius` (mm) and `parameters.lid_lip` (mm) for rounded walls and interlocking lids.
