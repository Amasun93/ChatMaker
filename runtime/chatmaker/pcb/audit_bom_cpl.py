"""Independent BOM + CPL (Pick-and-Place) cross-check, LCSC feeder fee estimator, and solderability auditor."""

from __future__ import annotations

import csv
from pathlib import Path
import re
from typing import Any

from .blocks import EXTENDED_FEEDER_FEE_CNY, PARTS_BY_LCSC


_HARD_HAND_SOLDER_PATTERNS = ("QFN", "DFN", "BGA", "LGA", "WLCSP", "0201", "01005")
_MEDIUM_HAND_SOLDER_PATTERNS = ("0402", "TSSOP", "QFP")
_LCSC_CODE_RE = re.compile(r"\bC\d{4,}\b", re.IGNORECASE)


def _read_delimited_rows(path: Path) -> list[dict[str, str]]:
    raw_bytes = path.read_bytes()
    text: str | None = None
    for encoding in ("utf-8-sig", "utf-8", "gb18030", "utf-16"):
        try:
            text = raw_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise ValueError(f"cannot_decode_table:{path}")
    delimiter = "\t" if path.suffix.lower() == ".tsv" or "\t" in text.splitlines()[0] else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    rows: list[dict[str, str]] = []
    for row in reader:
        cleaned = {str(k).strip(): str(v).strip() for k, v in row.items() if k is not None}
        if any(cleaned.values()):
            rows.append(cleaned)
    return rows


def _pick_col(row: dict[str, str], aliases: tuple[str, ...]) -> str:
    lowered = {k.lower(): v for k, v in row.items()}
    for alias in aliases:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    return ""


def _split_designators(raw: str) -> list[str]:
    return [part.strip() for part in re.split(r"[,;\s]+", raw or "") if part.strip()]


def _parse_mm(raw: str) -> float | None:
    cleaned = re.sub(r"mm$", "", (raw or "").strip(), flags=re.IGNORECASE).strip()
    if not cleaned:
        return None
    return float(cleaned)


def audit_bom_cpl(
    bom_path: Path,
    cpl_path: Path | None = None,
    *,
    board_size_mm: dict[str, float] | None = None,
    board_bbox_mm: dict[str, float] | None = None,
    hand_solder: bool = False,
) -> dict[str, Any]:
    """Verify BOM LCSC parts, feeder fee risk, hand-solder packages, and CPL consistency."""
    bom_file = Path(bom_path).expanduser().resolve()
    if not bom_file.is_file():
        raise FileNotFoundError(f"bom_not_found:{bom_file}")

    bom_rows = _read_delimited_rows(bom_file)
    if not bom_rows:
        raise ValueError("empty_bom_file")

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    bom_designators: dict[str, dict[str, str]] = {}
    basic_kinds = 0
    extended_kinds = 0
    unknown_kinds = 0
    extended_items: list[dict[str, str]] = []

    for idx, row in enumerate(bom_rows, start=1):
        des_raw = _pick_col(row, ("Designator", "位号", "Ref", "Reference"))
        comment = _pick_col(row, ("Comment", "Name", "Value", "器件名称", "名称"))
        footprint = _pick_col(row, ("Footprint", "封装"))
        lcsc_raw = _pick_col(row, ("LCSC Part #", "LCSC", "Supplier Part", "立创商城编号", "商城编号"))
        lib_raw = _pick_col(row, ("Library Type", "库类别", "基础库/扩展库"))
        dnp_raw = _pick_col(row, ("DNP", "Populate", "是否贴片"))

        if dnp_raw.upper() in {"DNP", "NO", "FALSE", "0", "不贴"}:
            continue

        des_list = _split_designators(des_raw)
        if not des_list:
            errors.append({"code": "BOM_MISSING_DESIGNATOR", "message": f"BOM 第 {idx} 行缺少位号（Designator）。"})
            continue

        lcsc_match = _LCSC_CODE_RE.search(lcsc_raw)
        lcsc_code = lcsc_match.group(0).upper() if lcsc_match else ""
        if not lcsc_code:
            warnings.append({
                "code": "MISSING_LCSC_PART",
                "message": f"位号 {','.join(des_list)}（{comment or footprint}）未填写立创商城编号（C编号），SMT 配单时无法自动匹配。",
            })

        catalog_entry = PARTS_BY_LCSC.get(lcsc_code)
        lib_class = "Unknown"
        if "basic" in lib_raw.lower() or "基础" in lib_raw:
            lib_class = "Basic"
        elif "extend" in lib_raw.lower() or "扩展" in lib_raw:
            lib_class = "Extended"
        elif catalog_entry:
            lib_class = str(catalog_entry.get("library_class", "Unknown"))

        if lib_class == "Basic":
            basic_kinds += 1
        elif lib_class == "Extended":
            extended_kinds += 1
            extended_items.append({
                "designators": ",".join(des_list),
                "lcsc": lcsc_code or "N/A",
                "name": comment or footprint,
            })
        else:
            unknown_kinds += 1

        fp_upper = footprint.upper()
        if hand_solder:
            if any(pat in fp_upper for pat in _HARD_HAND_SOLDER_PATTERNS):
                warnings.append({
                    "code": "HAND_SOLDER_HARD_PACKAGE",
                    "message": f"位号 {','.join(des_list)} 使用了 {footprint} 封装，无外露引脚或极小，极难手工焊接，建议改走 SMT 或换封装。",
                })
            elif any(pat in fp_upper for pat in _MEDIUM_HAND_SOLDER_PATTERNS):
                warnings.append({
                    "code": "HAND_SOLDER_PRECISION_PACKAGE",
                    "message": f"位号 {','.join(des_list)} 使用了 {footprint} 封装，手焊需要尖头烙铁或热风枪。",
                })

        for des in des_list:
            if des in bom_designators:
                errors.append({"code": "DUPLICATE_BOM_DESIGNATOR", "message": f"BOM 中位号 {des} 重复出现。"})
            bom_designators[des] = {"comment": comment, "footprint": footprint, "lcsc": lcsc_code}

    cpl_designators: dict[str, dict[str, Any]] = {}
    out_of_bounds_parts: list[dict[str, Any]] = []
    if cpl_path is not None:
        cpl_file = Path(cpl_path).expanduser().resolve()
        if not cpl_file.is_file():
            raise FileNotFoundError(f"cpl_not_found:{cpl_file}")
        cpl_rows = _read_delimited_rows(cpl_file)
        for idx, row in enumerate(cpl_rows, start=1):
            des = _pick_col(row, ("Designator", "位号", "Ref"))
            x_raw = _pick_col(row, ("Mid X", "PosX", "X", "中心点X"))
            y_raw = _pick_col(row, ("Mid Y", "PosY", "Y", "中心点Y"))
            layer = _pick_col(row, ("Layer", "层", "Side"))
            rot = _pick_col(row, ("Rotation", "Rot", "旋转角度"))
            if not des:
                errors.append({"code": "CPL_MISSING_DESIGNATOR", "message": f"坐标文件第 {idx} 行缺少位号。"})
                continue
            try:
                x_val = _parse_mm(x_raw)
                y_val = _parse_mm(y_raw)
            except ValueError:
                errors.append({"code": "CPL_INVALID_COORD", "message": f"坐标文件位号 {des} 的坐标无效: ({x_raw}, {y_raw})。"})
                continue
            if x_val is None or y_val is None:
                errors.append({"code": "CPL_EMPTY_COORD", "message": f"坐标文件位号 {des} 缺少 X/Y 坐标。"})
                continue

            cpl_designators[des] = {"x_mm": x_val, "y_mm": y_val, "layer": layer, "rotation": rot}

            if board_bbox_mm is not None:
                if (
                    x_val < board_bbox_mm["min_x"]
                    or x_val > board_bbox_mm["max_x"]
                    or y_val < board_bbox_mm["min_y"]
                    or y_val > board_bbox_mm["max_y"]
                ):
                    out_of_bounds_parts.append({"designator": des, "x_mm": x_val, "y_mm": y_val})
            elif board_size_mm is not None:
                w = float(board_size_mm["width_mm"])
                h = float(board_size_mm["height_mm"])
                if x_val < -w or x_val > w or y_val < -h or y_val > h:
                    out_of_bounds_parts.append({"designator": des, "x_mm": x_val, "y_mm": y_val})

        missing_in_cpl = sorted(set(bom_designators) - set(cpl_designators))
        extra_in_cpl = sorted(set(cpl_designators) - set(bom_designators))
        if missing_in_cpl:
            errors.append({
                "code": "MISSING_IN_CPL",
                "message": f"BOM 中有 {len(missing_in_cpl)} 个位号在贴片坐标(CPL)里缺失：{', '.join(missing_in_cpl[:10])}。",
                "designators": missing_in_cpl,
            })
        if extra_in_cpl:
            errors.append({
                "code": "EXTRA_IN_CPL",
                "message": f"贴片坐标(CPL)中多出 {len(extra_in_cpl)} 个不在 BOM 里的位号：{', '.join(extra_in_cpl[:10])}。",
                "designators": extra_in_cpl,
            })
        if out_of_bounds_parts:
            errors.append({
                "code": "CPL_OUT_OF_BOARD",
                "message": f"发现 {len(out_of_bounds_parts)} 个器件坐标超出板框范围（示例：{out_of_bounds_parts[0]}）。",
                "samples": out_of_bounds_parts[:5],
            })

    return {
        "success": len(errors) == 0,
        "bom_part_count": len(bom_designators),
        "cpl_part_count": len(cpl_designators) if cpl_path is not None else None,
        "library_breakdown": {
            "basic_kinds": basic_kinds,
            "extended_kinds": extended_kinds,
            "unknown_kinds": unknown_kinds,
            "extended_items": extended_items,
            "estimated_smt_feeder_fee_cny": round(extended_kinds * EXTENDED_FEEDER_FEE_CNY, 2),
            "pricing_provenance": "estimated_reference_only",
        },
        "errors": errors,
        "warnings": warnings,
    }
