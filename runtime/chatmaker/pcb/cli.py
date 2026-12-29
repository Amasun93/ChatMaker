"""Unified JSON CLI entrypoint for ChatPCB (`chatmaker-pcb`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from ..cli_json import print_json_utf8
from .audit_bom_cpl import audit_bom_cpl
from .audit_gerber import audit_gerber
from .blocks import list_blocks, plan_board
from .eda_runtime import copilot_status, eda_status, order_preflight
from .pinout_card import render_pinout_card


def execute_request(request: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(request, dict):
        raise ValueError("request_must_be_object")
    action = str(request.get("action") or "").strip().lower()
    if not action:
        raise ValueError("missing_action")

    if action == "eda-status":
        return eda_status()
    if action == "copilot-status":
        return copilot_status()
    if action == "list-blocks":
        return list_blocks()
    if action == "plan-board":
        spec = request.get("spec") if isinstance(request.get("spec"), dict) else request
        return plan_board(spec)
    if action == "audit-gerber":
        path_val = request.get("gerber_path") or request.get("path")
        if not path_val:
            raise ValueError("missing_gerber_path")
        min_edge = float(request.get("min_drill_edge_mm", 0.30))
        return audit_gerber(Path(str(path_val)), min_drill_edge_mm=min_edge)
    if action == "audit-bom-cpl":
        bom_val = request.get("bom_path")
        if not bom_val:
            raise ValueError("missing_bom_path")
        cpl_val = request.get("cpl_path")
        return audit_bom_cpl(
            Path(str(bom_val)),
            Path(str(cpl_val)) if cpl_val else None,
            board_size_mm=request.get("board_size_mm"),
            board_bbox_mm=request.get("board_bbox_mm"),
            hand_solder=bool(request.get("hand_solder", False)),
        )
    if action == "render-pinout-card":
        out_val = request.get("output_path")
        if not out_val:
            raise ValueError("missing_output_path")
        payload = request.get("payload") if isinstance(request.get("payload"), dict) else request
        images = request.get("preview_images") if isinstance(request.get("preview_images"), list) else None
        return render_pinout_card(payload, Path(str(out_val)), preview_images=images)
    if action == "order-preflight":
        return order_preflight(request)

    raise ValueError(f"unsupported_action:{action}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChatMaker ChatPCB structured JSON CLI.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--request-json", help="JSON request string, or '-' to read from stdin.")
    group.add_argument("--request-file", type=Path, help="Path to UTF-8 JSON request file.")
    args = parser.parse_args(argv)

    try:
        if args.request_file is not None:
            raw = args.request_file.read_text(encoding="utf-8-sig")
        elif args.request_json == "-":
            raw = sys.stdin.read().lstrip("\ufeff")
        else:
            raw = args.request_json.lstrip("\ufeff")
        request = json.loads(raw)
        result = execute_request(request)
    except Exception as exc:
        result = {
            "success": False,
            "error": "chatpcb_request_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }
    print_json_utf8(result)
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
