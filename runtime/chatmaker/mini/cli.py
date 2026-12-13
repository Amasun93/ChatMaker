"""Unified JSON CLI entrypoint for ChatMini (`chatmaker-mini`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from .audit import audit_project
from .capabilities import list_capabilities, plan_mini
from .devtools_runtime import devtools_status, install_devtools, run_devtools_cli
from .scaffold import scaffold_project


def execute_request(request: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(request, dict):
        raise ValueError("request_must_be_object")
    action = str(request.get("action") or "").strip().lower()
    if not action:
        raise ValueError("missing_action")

    if action == "list-capabilities":
        return list_capabilities()
    if action == "plan-mini":
        spec = request.get("spec") if isinstance(request.get("spec"), dict) else request
        return plan_mini(spec)
    if action == "scaffold":
        out_val = request.get("output_dir") or request.get("project_dir")
        if not out_val:
            raise ValueError("missing_output_dir")
        caps = request.get("capabilities") if isinstance(request.get("capabilities"), list) else None
        return scaffold_project(
            Path(str(out_val)),
            project_name=str(request.get("project_name") or "ChatMini Lab"),
            appid=str(request.get("appid") or "touristappid"),
            capabilities=caps,
            include_ble_firmware=bool(request.get("include_ble_firmware", False)),
        )
    if action == "audit":
        proj_val = request.get("project_dir") or request.get("path")
        if not proj_val:
            raise ValueError("missing_project_dir")
        return audit_project(Path(str(proj_val)))
    if action == "devtools-status":
        return devtools_status()
    if action == "install-devtools":
        return install_devtools(
            confirmed=bool(request.get("confirmed", False)),
            install_dir=str(request["install_dir"]) if request.get("install_dir") else None,
        )
    if action in {"open", "preview"}:
        proj_val = request.get("project_dir") or request.get("project_path")
        if not proj_val:
            raise ValueError("missing_project_dir")
        qr_val = request.get("qr_output_path")
        return run_devtools_cli(
            action,
            Path(str(proj_val)),
            output_qr_path=Path(str(qr_val)) if qr_val else None,
        )

    raise ValueError(f"unsupported_action:{action}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChatMaker ChatMini structured JSON CLI.")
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
            "error": "chatmini_request_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
