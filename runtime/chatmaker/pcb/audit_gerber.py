"""Independent stdlib-only Gerber (RS-274X) and Excellon drill fabrication package auditor."""

from __future__ import annotations

from pathlib import Path
import re
import tempfile
from typing import Any
import zipfile

from .blocks import JLC_FREE_MAX_HEIGHT_MM, JLC_FREE_MAX_WIDTH_MM


_FS_RE = re.compile(r"%FS[LT][AI]X(\d)(\d)Y(\d)(\d)\*%")
_GERBER_COORD_RE = re.compile(r"(?:X([+-]?\d+))?(?:Y([+-]?\d+))?D0?([123])\*")
_EXCELLON_COORD_RE = re.compile(r"^(?:X([+-]?\d+(?:\.\d+)?))?(?:Y([+-]?\d+(?:\.\d+)?))?$")


def _classify_layer(filename: str) -> str:
    upper = filename.upper()
    if upper.endswith((".DRL", ".XLN")) or ("DRILL" in upper and upper.endswith(".TXT")):
        return "drill"
    if upper.endswith((".GKO", ".GM1")) or "EDGE_CUTS" in upper or "OUTLINE" in upper or "BOARD_OUTLINE" in upper:
        return "outline"
    if upper.endswith(".GTL") or "F_CU" in upper or "TOPLAYER" in upper:
        return "top_copper"
    if upper.endswith(".GBL") or "B_CU" in upper or "BOTTOMLAYER" in upper:
        return "bottom_copper"
    if upper.endswith(".GTS") or "F_MASK" in upper or "TOPSOLDERMASK" in upper:
        return "top_mask"
    if upper.endswith(".GBS") or "B_MASK" in upper or "BOTTOMSOLDERMASK" in upper:
        return "bottom_mask"
    if upper.endswith(".GTO") or "F_SILKS" in upper or "TOPSILK" in upper:
        return "top_silk"
    if upper.endswith(".GBO") or "B_SILKS" in upper or "BOTTOMSILK" in upper:
        return "bottom_silk"
    if upper.endswith((".G1", ".GL2", ".IN1")):
        return "inner_copper_1"
    if upper.endswith((".G2", ".GL3", ".IN2")):
        return "inner_copper_2"
    return "other"


def _parse_gerber_segments(text: str) -> tuple[list[tuple[tuple[float, float], tuple[float, float]]], list[str]]:
    notes: list[str] = []
    unit_scale = 1.0  # mm
    if "%MOIN*%" in text:
        unit_scale = 25.4
    elif "%MOMM*%" not in text:
        notes.append("missing_MO_unit_assuming_mm")

    fs_match = _FS_RE.search(text)
    if fs_match:
        x_dec = int(fs_match.group(2))
        y_dec = int(fs_match.group(4))
        leading_zero_omit = "%FSLA" in fs_match.group(0) or "%FSLT" in fs_match.group(0)
        x_int = int(fs_match.group(1))
        y_int = int(fs_match.group(3))
    else:
        x_int, x_dec, y_int, y_dec = 4, 4, 4, 4
        leading_zero_omit = True
        notes.append("missing_FS_header_assuming_4_4_mm")

    def decode(raw: str | None, int_digits: int, dec_digits: int, prev: float) -> float:
        if raw is None:
            return prev
        sign = -1.0 if raw.startswith("-") else 1.0
        digits = raw.lstrip("+-")
        total = int_digits + dec_digits
        if not leading_zero_omit:
            digits = digits.ljust(total, "0")
        val = int(digits) / (10 ** dec_digits)
        return sign * val * unit_scale

    cur_x, cur_y = 0.0, 0.0
    segments: list[tuple[tuple[float, float], tuple[float, float]]] = []
    for line in text.replace("\r", "\n").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("%") or stripped.startswith("G04"):
            continue
        for match in _GERBER_COORD_RE.finditer(stripped):
            nx = decode(match.group(1), x_int, x_dec, cur_x)
            ny = decode(match.group(2), y_int, y_dec, cur_y)
            op = match.group(3)
            if op == "1":
                segments.append(((cur_x, cur_y), (nx, ny)))
            cur_x, cur_y = nx, ny
    return segments, notes


def _parse_excellon_holes(text: str) -> tuple[list[tuple[float, float]], list[str]]:
    notes: list[str] = []
    unit_scale = 1.0
    dec_places = 3
    if "INCH" in text:
        unit_scale = 25.4
        dec_places = 4
    elif "METRIC" not in text:
        notes.append("missing_excellon_unit_assuming_metric_mm")

    def decode_coord(raw: str | None, prev: float) -> float:
        if raw is None:
            return prev
        if "." in raw:
            return float(raw) * unit_scale
        return (int(raw) / (10 ** dec_places)) * unit_scale

    holes: list[tuple[float, float]] = []
    cur_x, cur_y = 0.0, 0.0
    in_header = True
    for line in text.splitlines():
        stripped = line.strip().upper()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped in {"%", "M95"}:
            in_header = False
            continue
        if stripped.startswith(("M48", "FMAT", "METRIC", "INCH", "T", "M30", "G05", "G90", "ICI")):
            if stripped.startswith("T") and "C" in stripped:
                continue
            if stripped.startswith("T") and len(stripped) <= 4:
                in_header = False
            continue
        if in_header and ("=" in stripped or "," in stripped):
            continue
        match = _EXCELLON_COORD_RE.match(stripped)
        if match and (match.group(1) is not None or match.group(2) is not None):
            cur_x = decode_coord(match.group(1), cur_x)
            cur_y = decode_coord(match.group(2), cur_y)
            holes.append((cur_x, cur_y))
    return holes, notes


def _check_outline_closure(segments: list[tuple[tuple[float, float], tuple[float, float]]], tol_mm: float = 0.05) -> bool:
    if len(segments) < 3:
        return False
    # Count endpoint degrees rounded to tolerance grid: every vertex in a closed loop has even degree >= 2.
    def key(pt: tuple[float, float]) -> tuple[int, int]:
        return (round(pt[0] / tol_mm), round(pt[1] / tol_mm))

    degrees: dict[tuple[int, int], int] = {}
    for p1, p2 in segments:
        k1, k2 = key(p1), key(p2)
        if k1 == k2:
            continue
        degrees[k1] = degrees.get(k1, 0) + 1
        degrees[k2] = degrees.get(k2, 0) + 1
    if not degrees:
        return False
    return all(deg >= 2 and deg % 2 == 0 for deg in degrees.values())


def _parse_gerber_flashes(text: str) -> list[tuple[float, float]]:
    """Parse Gerber D03 flash coordinates (pads/vias) using the same header rules."""
    unit_scale = 25.4 if "%MOIN*%" in text else 1.0
    fs_match = _FS_RE.search(text)
    if fs_match:
        x_int, x_dec = int(fs_match.group(1)), int(fs_match.group(2))
        y_int, y_dec = int(fs_match.group(3)), int(fs_match.group(4))
        leading_zero_omit = "%FSLA" in fs_match.group(0) or "%FSLT" in fs_match.group(0)
    else:
        x_int, x_dec, y_int, y_dec = 4, 4, 4, 4
        leading_zero_omit = True

    def decode(raw: str | None, int_digits: int, dec_digits: int, prev: float) -> float:
        if raw is None:
            return prev
        sign = -1.0 if raw.startswith("-") else 1.0
        digits = raw.lstrip("+-")
        if not leading_zero_omit:
            digits = digits.ljust(int_digits + dec_digits, "0")
        return sign * (int(digits) / (10 ** dec_digits)) * unit_scale

    cur_x, cur_y = 0.0, 0.0
    flashes: list[tuple[float, float]] = []
    for line in text.replace("\r", "\n").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("%") or stripped.startswith("G04"):
            continue
        for match in _GERBER_COORD_RE.finditer(stripped):
            nx = decode(match.group(1), x_int, x_dec, cur_x)
            ny = decode(match.group(2), y_int, y_dec, cur_y)
            if match.group(3) == "3":
                flashes.append((nx, ny))
            cur_x, cur_y = nx, ny
    return flashes


def _analyze_copper_connectivity(
    top_segs: list[tuple[tuple[float, float], tuple[float, float]]],
    bot_segs: list[tuple[tuple[float, float], tuple[float, float]]],
    top_flashes: list[tuple[float, float]],
    bot_flashes: list[tuple[float, float]],
    holes: list[tuple[float, float]],
    *,
    tol_mm: float = 0.10,
) -> dict[str, Any]:
    """Stdlib union-find connectivity audit across top/bottom copper segments, flashes, and drills."""
    def cell(pt: tuple[float, float], layer: str) -> tuple[str, int, int]:
        return (layer, round(pt[0] / tol_mm), round(pt[1] / tol_mm))

    parent: dict[tuple[str, int, int], tuple[str, int, int]] = {}
    node_count: dict[tuple[str, int, int], int] = {}

    def find(x: tuple[str, int, int]) -> tuple[str, int, int]:
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a: tuple[str, int, int], b: tuple[str, int, int]) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    def ensure(x: tuple[str, int, int]) -> None:
        if x not in parent:
            parent[x] = x
            node_count[x] = 0

    for layer, segs in (("T", top_segs), ("B", bot_segs)):
        for p1, p2 in segs:
            k1, k2 = cell(p1, layer), cell(p2, layer)
            ensure(k1)
            ensure(k2)
            node_count[k1] += 1
            node_count[k2] += 1
            union(k1, k2)

    for layer, flashes in (("T", top_flashes), ("B", bot_flashes)):
        for pt in flashes:
            k = cell(pt, layer)
            ensure(k)

    # Link top and bottom copper at plated/via drill locations within tolerance grid.
    top_cells = {k for k in parent if k[0] == "T"}
    bot_cells = {k for k in parent if k[0] == "B"}
    via_links = 0
    for hx, hy in holes:
        gx, gy = round(hx / tol_mm), round(hy / tol_mm)
        t_match = None
        b_match = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if t_match is None and ("T", gx + dx, gy + dy) in top_cells:
                    t_match = ("T", gx + dx, gy + dy)
                if b_match is None and ("B", gx + dx, gy + dy) in bot_cells:
                    b_match = ("B", gx + dx, gy + dy)
        if t_match is not None and b_match is not None:
            union(t_match, b_match)
            via_links += 1

    clusters: dict[tuple[str, int, int], dict[str, int]] = {}
    for k in parent:
        r = find(k)
        c = clusters.setdefault(r, {"nodes": 0, "seg_endpoints": 0})
        c["nodes"] += 1
        c["seg_endpoints"] += node_count.get(k, 0)

    isolated_single_segments = sum(1 for c in clusters.values() if c["nodes"] == 2 and c["seg_endpoints"] == 2)
    single_point_nodes = sum(1 for c in clusters.values() if c["nodes"] == 1 and c["seg_endpoints"] == 0)

    return {
        "top_segments": len(top_segs),
        "bottom_segments": len(bot_segs),
        "top_flashes": len(top_flashes),
        "bottom_flashes": len(bot_flashes),
        "via_bridge_count": via_links,
        "connected_cluster_count": len(clusters),
        "isolated_single_segments": isolated_single_segments,
        "unrouted_flash_points": single_point_nodes,
        "tolerance_mm": tol_mm,
        "potential_open_warning": isolated_single_segments > 0,
    }


def _audit_folder(folder: Path, *, min_drill_edge_mm: float = 0.30) -> dict[str, Any]:
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    if not files:
        return {
            "success": False,
            "error": "empty_gerber_directory",
            "errors": [{"code": "EMPTY_DIR", "message": "目录中未找到任何 Gerber 或钻孔文件。"}],
            "warnings": [],
            "unverified": [],
        }

    layers: dict[str, list[Path]] = {}
    for file in files:
        role = _classify_layer(file.name)
        layers.setdefault(role, []).append(file)

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    unverified: list[str] = []

    for required, msg in (
        ("outline", "缺少板框层（.GKO/.GM1/Edge_Cuts），板厂无法裁切外轮廓"),
        ("top_copper", "缺少顶层铜皮（.GTL/F_Cu）"),
        ("bottom_copper", "缺少底层铜皮（.GBL/B_Cu）"),
    ):
        if not layers.get(required):
            errors.append({"code": f"MISSING_{required.upper()}", "message": msg})

    for recommended, msg in (
        ("top_mask", "未检测到顶层阻焊层（.GTS/F_Mask），请核对是否裸铜"),
        ("bottom_mask", "未检测到底层阻焊层（.GBS/B_Mask）"),
    ):
        if not layers.get(recommended):
            warnings.append({"code": f"MISSING_{recommended.upper()}", "message": msg})

    board_bbox: dict[str, float] | None = None
    board_size: dict[str, float] | None = None
    outline_closed: bool | None = None
    within_free_size: bool | None = None

    if layers.get("outline"):
        outline_file = layers["outline"][0]
        segs, notes = _parse_gerber_segments(outline_file.read_text(encoding="utf-8", errors="replace"))
        unverified.extend(f"{outline_file.name}:{n}" for n in notes)
        if not segs:
            errors.append({"code": "EMPTY_OUTLINE", "message": f"板框文件 {outline_file.name} 未解析出有效轮廓线段。"})
        else:
            xs = [pt[0] for seg in segs for pt in seg]
            ys = [pt[1] for seg in segs for pt in seg]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            width = round(max_x - min_x, 3)
            height = round(max_y - min_y, 3)
            board_bbox = {"min_x": round(min_x, 3), "max_x": round(max_x, 3), "min_y": round(min_y, 3), "max_y": round(max_y, 3)}
            board_size = {"width_mm": width, "height_mm": height}
            outline_closed = _check_outline_closure(segs)
            if not outline_closed:
                errors.append({"code": "OPEN_OUTLINE", "message": f"板框文件 {outline_file.name} 轮廓未完全闭合，可能被板厂退回工程确认。"})
            within_free_size = width <= JLC_FREE_MAX_WIDTH_MM and height <= JLC_FREE_MAX_HEIGHT_MM
            if not within_free_size:
                warnings.append({
                    "code": "EXCEEDS_FREE_SIZE",
                    "message": f"实测板框尺寸 {width}x{height}mm 超出 100x100mm 常见免费券范围。",
                })

    total_holes = 0
    all_holes: list[tuple[float, float]] = []
    out_of_bounds_holes: list[dict[str, float]] = []
    near_edge_holes: list[dict[str, float]] = []
    for drill_file in layers.get("drill", []):
        holes, notes = _parse_excellon_holes(drill_file.read_text(encoding="utf-8", errors="replace"))
        unverified.extend(f"{drill_file.name}:{n}" for n in notes)
        total_holes += len(holes)
        all_holes.extend(holes)
        if board_bbox is not None:
            for hx, hy in holes:
                if (
                    hx < board_bbox["min_x"]
                    or hx > board_bbox["max_x"]
                    or hy < board_bbox["min_y"]
                    or hy > board_bbox["max_y"]
                ):
                    out_of_bounds_holes.append({"x_mm": round(hx, 3), "y_mm": round(hy, 3)})
                else:
                    edge_dist = min(
                        hx - board_bbox["min_x"],
                        board_bbox["max_x"] - hx,
                        hy - board_bbox["min_y"],
                        board_bbox["max_y"] - hy,
                    )
                    if edge_dist < min_drill_edge_mm:
                        near_edge_holes.append({"x_mm": round(hx, 3), "y_mm": round(hy, 3), "edge_dist_mm": round(edge_dist, 3)})

    if out_of_bounds_holes:
        errors.append({
            "code": "DRILL_OUT_OF_BOARD",
            "message": f"发现 {len(out_of_bounds_holes)} 个钻孔落在板框外面（示例：{out_of_bounds_holes[0]}）。",
            "samples": out_of_bounds_holes[:5],
        })
    if near_edge_holes:
        warnings.append({
            "code": "DRILL_TOO_CLOSE_TO_EDGE",
            "message": f"有 {len(near_edge_holes)} 个钻孔距板边不足 {min_drill_edge_mm}mm，可能破孔或铣边损伤。",
            "samples": near_edge_holes[:5],
        })

    top_segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    bot_segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    top_flashes: list[tuple[float, float]] = []
    bot_flashes: list[tuple[float, float]] = []
    if layers.get("top_copper"):
        raw_top = layers["top_copper"][0].read_text(encoding="utf-8", errors="replace")
        top_segs, t_notes = _parse_gerber_segments(raw_top)
        top_flashes = _parse_gerber_flashes(raw_top)
        unverified.extend(f"{layers['top_copper'][0].name}:{n}" for n in t_notes)
    if layers.get("bottom_copper"):
        raw_bot = layers["bottom_copper"][0].read_text(encoding="utf-8", errors="replace")
        bot_segs, b_notes = _parse_gerber_segments(raw_bot)
        bot_flashes = _parse_gerber_flashes(raw_bot)
        unverified.extend(f"{layers['bottom_copper'][0].name}:{n}" for n in b_notes)

    copper_connectivity = _analyze_copper_connectivity(
        top_segs, bot_segs, top_flashes, bot_flashes, all_holes
    )
    if copper_connectivity["isolated_single_segments"] > 0:
        warnings.append({
            "code": "ISOLATED_COPPER_SEGMENT",
            "message": (
                f"独立连通复核发现 {copper_connectivity['isolated_single_segments']} 条孤立悬浮铜线段，"
                "请重开工程确认是否未接通或残留废线。"
            ),
        })

    visual_review_checks: list[str] = []
    if layers.get("bottom_silk"):
        visual_review_checks.append(
            "检测到背面丝印层：请在水平翻转后的背面图确认文字方向为正字，避免做出来变镜像字。"
        )
    if layers.get("outline"):
        visual_review_checks.append(
            "请核对 USB-C / 侧向接口是否朝板外并伸出板边约 0.3–1.0mm，金属壳下方避免走高压/5V 线。"
        )

    return {
        "success": len(errors) == 0,
        "layers_detected": {k: [p.name for p in v] for k, v in sorted(layers.items())},
        "board_bbox_mm": board_bbox,
        "board_size_mm": board_size,
        "outline_closed": outline_closed,
        "within_jlc_free_100x100": within_free_size,
        "drill_hole_count": total_holes,
        "copper_connectivity": copper_connectivity,
        "visual_review_checks": visual_review_checks,
        "errors": errors,
        "warnings": warnings,
        "unverified": unverified,
    }


def audit_gerber(path: Path, *, min_drill_edge_mm: float = 0.30) -> dict[str, Any]:
    """Audit a Gerber directory or .zip fabrication package independently of the EDA."""
    target = Path(path).expanduser().resolve()
    if not target.exists():
        raise FileNotFoundError(f"gerber_path_not_found:{target}")
    if target.is_dir():
        result = _audit_folder(target, min_drill_edge_mm=min_drill_edge_mm)
        result["source"] = str(target)
        return result
    if target.is_file() and target.suffix.lower() == ".zip":
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(target) as archive:
                archive.extractall(tmp)
            result = _audit_folder(Path(tmp), min_drill_edge_mm=min_drill_edge_mm)
            result["source"] = str(target)
            return result
    raise ValueError(f"unsupported_gerber_target:{target}")
