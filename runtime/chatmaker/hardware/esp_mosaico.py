"""Safe Vibe Mode toolchain management and ESP-Iris upload chain for ESP-Mosaico V1.2."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
from typing import Any, Callable, Mapping

from chatmaker.runtime_info import identity


BOARD_ID = "esp-mosaico-v1-2"
PINNED_IDF_COMMIT = "7b9cc1ac79f865983f59bb8ff3ff43eb74ff1dbe"
TARGET = "esp32s31"
WINDOWS_SAFE_TOOLS_MAX_LEN = 16
DOMESTIC_IDF_ASSETS = "dl.espressif.cn/github_assets"
SUPPORTED_ACTIONS = (
    "doctor",
    "prepare-environment",
    "status",
    "reconcile",
    "upload",
    "system-update",
    "screenshot",
    "logs",
)

RunnerFn = Callable[[list[str], Mapping[str, str] | None], dict[str, Any]]


def _is_reparse_or_link(path: Path) -> bool:
    try:
        if path.is_symlink():
            return True
        attrs = getattr(path.lstat(), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400))


def check_windows_tools_path(
    path_str: str,
    *,
    is_windows: bool | None = None,
    reparse_checker: Callable[[Path], bool] | None = None,
) -> dict[str, Any]:
    """Validate that Windows IDF_TOOLS_PATH is a short physical folder avoiding 260-char MAX_PATH."""
    win = (os.name == "nt") if is_windows is None else bool(is_windows)
    if not win:
        return {"ok": True, "risk_code": None, "warning": None}
    normalized = str(path_str).strip()
    checker = _is_reparse_or_link if reparse_checker is None else reparse_checker
    if checker(Path(normalized)):
        return {
            "ok": False,
            "risk_code": "windows_reparse_path_risk",
            "warning": (
                f"Windows 上 IDF_TOOLS_PATH ({normalized}) 为符号链接或目录联接，"
                "GCC 仍会解析回真实长路径；请改为真实物理短目录（如 D:\\et）。"
            ),
        }
    if len(normalized) > WINDOWS_SAFE_TOOLS_MAX_LEN:
        return {
            "ok": False,
            "risk_code": "windows_max_path_risk",
            "warning": (
                f"Windows 上 IDF_TOOLS_PATH ({normalized}, 长度 {len(normalized)}) 过长，"
                "GCC 展开 picolibc.specs 头文件路径易超 260 字符导致找不到 <charconv>；"
                "建议改为超短物理目录（如 D:\\et）。"
            ),
        }
    return {"ok": True, "risk_code": None, "warning": None}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def resolve_paths(request: Mapping[str, Any]) -> dict[str, Path]:
    idf_raw = (
        request.get("idf_path")
        or os.environ.get("CHATMAKER_MOSAICO_IDF_PATH")
        or os.environ.get("IDF_PATH")
        or r"D:\Espressif\esp-idf-mosaico"
    )
    tools_raw = (
        request.get("idf_tools_path")
        or os.environ.get("CHATMAKER_MOSAICO_IDF_TOOLS_PATH")
        or os.environ.get("IDF_TOOLS_PATH")
        or r"D:\et"
    )
    vibe_raw = (
        request.get("vibe_dir")
        or os.environ.get("CHATMAKER_MOSAICO_VIBE_DIR")
        or str(_repo_root() / "work" / "esp-mosaico-vibe")
    )
    return {
        "idf_path": Path(str(idf_raw)),
        "idf_tools_path": Path(str(tools_raw)),
        "vibe_dir": Path(str(vibe_raw)),
    }


def _normalize_project_arg(vibe_dir: Path, project: str | None) -> str | None:
    if not project:
        return None
    raw = str(project).strip()
    if not raw:
        return None
    candidate = Path(raw)
    if candidate.is_absolute():
        try:
            return candidate.relative_to(vibe_dir).as_posix()
        except ValueError:
            return str(candidate)
    if (vibe_dir / raw).exists():
        return Path(raw).as_posix()
    prefixed = f"projects/{raw}"
    if (vibe_dir / prefixed).exists():
        return prefixed
    return prefixed


def _ps_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _build_session_command(
    paths: Mapping[str, Path],
    inner_commands: list[str],
    *,
    is_windows: bool,
) -> list[str]:
    idf_path = str(paths["idf_path"])
    tools_path = str(paths["idf_tools_path"])
    vibe_dir = str(paths["vibe_dir"])
    if is_windows:
        joined = "; ".join(
            [
                "Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force",
                f"$env:IDF_TOOLS_PATH = {_ps_quote(tools_path)}",
                f"Set-Location {_ps_quote(idf_path)}",
                r".\export.ps1 | Out-Null",
                "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }",
                f"Set-Location {_ps_quote(vibe_dir)}",
                *inner_commands,
            ]
        )
        return ["powershell", "-NoProfile", "-Command", joined]
    joined = " && ".join(
        [
            f"export IDF_TOOLS_PATH={shlex.quote(tools_path)}",
            f". {shlex.quote(str(paths['idf_path'] / 'export.sh'))} >/dev/null",
            f"cd {shlex.quote(vibe_dir)}",
            *inner_commands,
        ]
    )
    return ["bash", "-lc", joined]


def _default_runner(command: list[str], env: Mapping[str, str] | None = None) -> dict[str, Any]:
    merged_env = dict(os.environ)
    if env:
        merged_env.update(env)
    completed = subprocess.run(
        command,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
        check=False,
        env=merged_env,
    )
    return {
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }


def _extract_last_json(stdout: str, *, required_key: str | None = None) -> dict[str, Any] | None:
    for line in reversed([item.strip() for item in stdout.splitlines() if item.strip()]):
        if line.startswith("{") and line.endswith("}"):
            try:
                parsed = json.loads(line)
                if isinstance(parsed, dict) and (required_key is None or required_key in parsed):
                    return parsed
            except json.JSONDecodeError:
                continue
    return None


def _inspect_setup(paths: Mapping[str, Path], *, is_windows: bool) -> dict[str, Any]:
    idf_path = paths["idf_path"]
    tools_path = paths["idf_tools_path"]
    vibe_dir = paths["vibe_dir"]
    short_check = check_windows_tools_path(str(tools_path), is_windows=is_windows)

    export_script = idf_path / ("export.ps1" if is_windows else "export.sh")
    mosaico_cli = vibe_dir / "mosaico.py"
    idf_env = tools_path / "idf-env.json"

    checks = {
        "idf_repo_present": export_script.is_file(),
        "idf_tools_present": idf_env.is_file(),
        "vibe_workspace_present": mosaico_cli.is_file(),
        "windows_short_path_ok": short_check["ok"],
    }
    missing = [
        name
        for name, ok in (
            ("esp-idf-mosaico", checks["idf_repo_present"]),
            ("esp32s31-tools", checks["idf_tools_present"]),
            ("esp-mosaico-vibe", checks["vibe_workspace_present"]),
        )
        if not ok
    ]
    return {
        "paths": {key: str(val) for key, val in paths.items()},
        "checks": checks,
        "missing": missing,
        "short_path_check": short_check,
        "already_ready": not missing and short_check["ok"],
        "download_needed": bool(missing),
    }


def _prepare_steps(paths: Mapping[str, Path], missing: list[str], *, is_windows: bool) -> list[str]:
    if not missing:
        return []
    tools_path = str(paths["idf_tools_path"])
    idf_path = str(paths["idf_path"])
    vibe_dir = str(paths["vibe_dir"])
    steps: list[str] = []
    if "esp-idf-mosaico" in missing:
        steps.append(
            f"克隆固定版本 ESP-IDF (commit {PINNED_IDF_COMMIT}) 及子模块到 {idf_path}"
        )
    if "esp32s31-tools" in missing:
        if is_windows:
            steps.append(
                f"设置 $env:IDF_TOOLS_PATH = '{tools_path}'; "
                f"$env:IDF_GITHUB_ASSETS = '{DOMESTIC_IDF_ASSETS}'; "
                f"执行 {idf_path}\\install.ps1 {TARGET}"
            )
        else:
            steps.append(
                f"设置 IDF_TOOLS_PATH={tools_path} 与 IDF_GITHUB_ASSETS={DOMESTIC_IDF_ASSETS}，"
                f"执行 {idf_path}/install.sh {TARGET}"
            )
    if "esp-mosaico-vibe" in missing:
        steps.append(f"克隆 esp-mosaico-vibe 工作区（含 submodules）到 {vibe_dir}")
    return steps


def _check_gateway_reconcile(
    paths: Mapping[str, Path],
    project_arg: str,
    requested_device_id: str | None,
    run: RunnerFn,
    *,
    is_windows: bool,
) -> tuple[list[str], dict[str, Any] | None]:
    status_cmd = _build_session_command(
        paths,
        ["python mosaico.py iris status --all --json"],
        is_windows=is_windows,
    )
    status_res = run(status_cmd, None)
    parsed = _extract_last_json(status_res.get("stdout", "")) if status_res.get("returncode") == 0 else None
    orphaned_ids: list[str] = []
    if parsed:
        for gw in parsed.get("gateways", []):
            if gw.get("state") == "orphaned":
                for dev_id in gw.get("device_ids", []):
                    if dev_id and dev_id not in orphaned_ids:
                        orphaned_ids.append(str(dev_id))
    target_ids = [requested_device_id] if requested_device_id and not orphaned_ids else orphaned_ids
    reconciled: list[str] = []
    for dev_id in target_ids:
        rec_cmd = _build_session_command(
            paths,
            [
                f"python mosaico.py iris reconcile --device-id {shlex.quote(dev_id)} "
                f"--project {shlex.quote(project_arg)}"
            ],
            is_windows=is_windows,
        )
        rec_res = run(rec_cmd, None)
        if rec_res.get("returncode") == 0:
            reconciled.append(dev_id)
    return reconciled, parsed


def execute_request(
    request: Mapping[str, Any],
    *,
    runner: RunnerFn | None = None,
    is_windows: bool | None = None,
) -> dict[str, Any]:
    """Execute a safe ESP-Mosaico toolchain or Vibe Mode device operation."""
    win = (os.name == "nt") if is_windows is None else bool(is_windows)
    run = _default_runner if runner is None else runner
    action = str(request.get("action") or "doctor").strip()
    if action not in SUPPORTED_ACTIONS:
        return {
            "success": False,
            "board_id": BOARD_ID,
            "action": action,
            "error": "unsupported_action",
            "supported_actions": list(SUPPORTED_ACTIONS),
        }

    paths = resolve_paths(request)
    setup = _inspect_setup(paths, is_windows=win)
    warnings: list[str] = []
    if not setup["short_path_check"]["ok"] and setup["short_path_check"]["warning"]:
        warnings.append(setup["short_path_check"]["warning"])

    if action == "prepare-environment":
        missing = setup["missing"]
        ready = setup["already_ready"]
        dry_run = bool(request.get("dry_run"))
        return {
            "success": True if (ready or dry_run) else False,
            "board_id": BOARD_ID,
            "action": action,
            "dry_run": dry_run,
            "pinned_idf_commit": PINNED_IDF_COMMIT,
            "target": TARGET,
            "already_ready": ready,
            "download_needed": bool(missing),
            "missing": missing,
            "paths": setup["paths"],
            "checks": setup["checks"],
            "warnings": warnings,
            "first_time_setup_steps": _prepare_steps(paths, missing, is_windows=win),
            "teacher_message": (
                "ESP-Mosaico 工具链已就绪，无需重复下载，后续改代码可直接增量推送。"
                if ready
                else "检测到首次配置缺失项，按 steps 一次性完成安装后即可复用增量推送。"
            ),
            "installation_performed": False,
        }

    if action == "doctor":
        base = {
            "board_id": BOARD_ID,
            "action": "doctor",
            "pinned_idf_commit": PINNED_IDF_COMMIT,
            "target": TARGET,
            "paths": setup["paths"],
            "checks": setup["checks"],
            "missing": setup["missing"],
            "warnings": warnings,
            "ready_for_compile": False,
        }
        if setup["missing"] or not setup["short_path_check"]["ok"]:
            return {
                **base,
                "success": False,
                "error": setup["short_path_check"]["risk_code"] or "toolchain_incomplete",
                "teacher_message": warnings[0] if warnings else "工具链未就绪，请先查看 prepare-environment。",
            }
        if request.get("dry_run"):
            return {
                **base,
                "success": True,
                "dry_run": True,
                "ready_for_compile": True,
                "teacher_message": "本地目录与短路径校验通过（试运行未启动网关）。",
            }
        cmd = _build_session_command(paths, ["python mosaico.py doctor --json"], is_windows=win)
        res = run(cmd, None)
        doctor_json = _extract_last_json(res.get("stdout", ""))
        ok = bool(res.get("returncode") == 0 and doctor_json and doctor_json.get("ok"))
        return {
            **base,
            "success": ok,
            "ready_for_compile": ok,
            "devices": (doctor_json or {}).get("iris", {}).get("devices", []),
            "mosaico_doctor": doctor_json,
            "stderr": res.get("stderr", "") if not ok else "",
            "teacher_message": (
                "ESP-Mosaico 工具链与短路径自检通过，可直接增量编译和推送。"
                if ok
                else "mosaico.py doctor 未通过，请检查设备连线或 ESP-IDF 工具链状态。"
            ),
        }

    if setup["missing"] or not setup["short_path_check"]["ok"]:
        return {
            "success": False,
            "board_id": BOARD_ID,
            "action": action,
            "error": setup["short_path_check"]["risk_code"] or "toolchain_incomplete",
            "missing": setup["missing"],
            "warnings": warnings,
            "code_compiled": False,
            "firmware_uploaded": False,
            "physical_effect_verified": False,
        }

    project_arg = _normalize_project_arg(paths["vibe_dir"], request.get("project"))
    if not project_arg:
        return {
            "success": False,
            "board_id": BOARD_ID,
            "action": action,
            "error": "project_required",
            "teacher_message": "请通过 --project 指定 Vibe 工程目录或名称（例如 rocket_blackbox）。",
            "code_compiled": False,
            "firmware_uploaded": False,
            "physical_effect_verified": False,
        }

    if action == "reconcile":
        reconciled, status_json = _check_gateway_reconcile(
            paths, project_arg, request.get("device_id"), run, is_windows=win
        )
        return {
            "success": True,
            "board_id": BOARD_ID,
            "action": "reconcile",
            "reconciled_devices": reconciled,
            "gateway_status": status_json,
        }

    if action == "status":
        cmd = _build_session_command(
            paths,
            [f"python mosaico.py iris device-status --project {shlex.quote(project_arg)} --json"],
            is_windows=win,
        )
        res = run(cmd, None)
        parsed = _extract_last_json(res.get("stdout", ""))
        ok = bool(res.get("returncode") == 0 and parsed and parsed.get("ok"))
        return {"success": ok, "board_id": BOARD_ID, "action": "status", "device_status": parsed, "stdout": res.get("stdout", ""), "stderr": res.get("stderr", "")}

    if action == "screenshot":
        shot_path = str(request.get("screenshot") or request.get("screenshot_path") or "").strip()
        if not shot_path:
            return {"success": False, "board_id": BOARD_ID, "action": "screenshot", "error": "screenshot_path_required"}
        shot_cmd_inner = (
            f"python mosaico.py iris screenshot {_ps_quote(shot_path) if win else shlex.quote(shot_path)} "
            f"--project {shlex.quote(project_arg)} --json"
        )
        res = run(_build_session_command(paths, [shot_cmd_inner], is_windows=win), None)
        parsed = _extract_last_json(res.get("stdout", ""))
        ok = bool(res.get("returncode") == 0 and parsed and parsed.get("capture"))
        return {"success": ok, "board_id": BOARD_ID, "action": "screenshot", "screenshot": shot_path, "result": parsed, "stderr": res.get("stderr", "")}

    if action == "logs":
        res = run(
            _build_session_command(
                paths,
                [f"python mosaico.py iris logs --project {shlex.quote(project_arg)} --snapshot"],
                is_windows=win,
            ),
            None,
        )
        return {
            "success": res.get("returncode") == 0,
            "board_id": BOARD_ID,
            "action": "logs",
            "stdout": res.get("stdout", ""),
            "stderr": res.get("stderr", ""),
        }

    # Safe upload / system-update chain (never raw idf.py flash / esptool write-flash).
    reconciled, _ = _check_gateway_reconcile(paths, project_arg, request.get("device_id"), run, is_windows=win)
    quoted_proj = shlex.quote(project_arg)
    update_inner = [
        f"python mosaico.py iris device-status --project {quoted_proj} --json",
        *(["if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }"] if win else []),
        f"python mosaico.py iris system-update --project {quoted_proj}",
        *(["if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }"] if win else []),
        f"python mosaico.py iris device-status --project {quoted_proj} --json",
        f"python mosaico.py iris logs --project {quoted_proj} --snapshot",
    ]
    shot_path = str(request.get("screenshot") or request.get("screenshot_path") or "").strip()
    if shot_path:
        shot_q = _ps_quote(shot_path) if win else shlex.quote(shot_path)
        update_inner.append(f"python mosaico.py iris screenshot {shot_q} --project {quoted_proj} --json")

    res = run(_build_session_command(paths, update_inner, is_windows=win), None)
    stdout = res.get("stdout", "")
    post_status = _extract_last_json(stdout, required_key="device")
    succeeded = res.get("returncode") == 0 and "iris system-update: succeeded" in stdout
    compiled = succeeded or ("system-update-bundle" in stdout and "bundle:" in stdout)
    return {
        "success": succeeded,
        "board_id": BOARD_ID,
        "action": "upload",
        "project": project_arg,
        "reconciled_devices": reconciled,
        "code_compiled": bool(compiled),
        "firmware_uploaded": bool(succeeded),
        "physical_effect_verified": False,
        "device_status": post_status,
        "warnings": warnings,
        "stdout": stdout,
        "stderr": res.get("stderr", ""),
        "teacher_message": (
            "已完成增量编译与 iris system-update 安全上板，请查看屏幕截图、串口日志并做真机物理互动确认。"
            if succeeded
            else "Vibe Mode 推送未完成，请检查 stdout/stderr 或板载 crash-index；已禁止绕过网关裸烧。"
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-json", help="JSON request object or '-' for stdin")
    parser.add_argument("--action", choices=SUPPORTED_ACTIONS, default=None)
    parser.add_argument("--project", help="Vibe project name or relative/absolute path")
    parser.add_argument("--device-id", help="Target ESP-Iris device ID for reconcile")
    parser.add_argument("--idf-path", help="Pinned ESP-IDF checkout directory")
    parser.add_argument("--idf-tools-path", help="Short ESP-IDF tools directory (e.g. D:\\et)")
    parser.add_argument("--vibe-dir", help="esp-mosaico-vibe workspace path")
    parser.add_argument("--screenshot", help="Optional PNG path to capture after upload/screenshot")
    parser.add_argument("--dry-run", action="store_true", default=None)
    parser.add_argument("--version", action="store_true")
    args = parser.parse_args(argv)

    if args.version:
        result = {"success": True, "action": "version", "board_id": BOARD_ID, "runtime": identity()}
        print(json.dumps(result, ensure_ascii=False))
        return 0

    request: dict[str, Any] = {}
    if args.request_json:
        raw = sys.stdin.read().lstrip("\ufeff") if args.request_json == "-" else args.request_json
        loaded = json.loads(raw)
        if not isinstance(loaded, dict):
            raise ValueError("request_must_be_object")
        request.update(loaded)
    for key in ("action", "project", "device_id", "idf_path", "idf_tools_path", "vibe_dir", "screenshot", "dry_run"):
        val = getattr(args, key)
        if val is not None:
            request[key] = val

    result = execute_request(request)
    result["runtime"] = identity()
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
