"""Read-only EDA installation probe, optional external copilot interface, and 4-step order preflight."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any, Callable, Mapping, Sequence

from chatmaker.installers import downloads

from .audit_bom_cpl import audit_bom_cpl
from .audit_gerber import audit_gerber


_DEFAULT_MIN_SUPPORTED_VERSION = (4, 1, 70)
_DEFAULT_JLC_DOWNLOAD_URL = "https://lceda.cn/page/download"
_DEFAULT_EASYEDA_DOWNLOAD_URL = "https://easyeda.com/page/download"
_DEFAULT_INSTALL_GUIDE_STEPS = [
    "打开官方下载页，选择【专业版】桌面客户端下载（不要下网页版或旧标准版）。",
    "按向导安装并记住安装目录；首次启动时选择【半离线模式】，无需登录账号即可本地画板、检 DRC 与导出 Gerber。",
    "安装完成后回到这里确认，ChatPCB 将自动接管检测、画板与核验（仅在最后打开在线下单页时才需登录嘉立创账号）。",
]
_VERSION_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def _parse_version_tuple(text: str) -> tuple[int, int, int] | None:
    match = _VERSION_RE.search(text or "")
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))


def load_lceda_tool_spec() -> dict[str, Any]:
    """Load maintained JLCEDA Pro download URLs, version bounds, and setup guide."""
    fallback = {
        "display_name": "嘉立创 EDA 专业版 (JLCEDA Pro)",
        "min_supported_version": "4.1.70",
        "verified_version": "4.1.128",
        "last_verified_date": "2026-12-13",
        "approx_installer_size_mb": "200-400",
        "login_required_for_design": False,
        "login_required_for_order": True,
        "recommended_mode": "HALF_OFFLINE",
        "domestic_download_note": "国内本土官网 CDN 直连，约 200-400MB 安装包在常规宽带下通常数十秒至 1-2 分钟即可下载完成。",
        "install_guide_steps": list(_DEFAULT_INSTALL_GUIDE_STEPS),
        "sources": [
            {"id": "lceda-cn-official", "kind": "domestic_official", "region": "mainland", "url": _DEFAULT_JLC_DOWNLOAD_URL},
            {"id": "easyeda-global-official", "kind": "official_fallback", "region": "international", "url": _DEFAULT_EASYEDA_DOWNLOAD_URL},
        ],
    }
    try:
        registry = downloads.load_runtime_sources()
        desktop = registry.get("desktop_tools")
        entry = desktop.get("lceda_pro") if isinstance(desktop, dict) else None
        if isinstance(entry, dict):
            merged = dict(fallback)
            merged.update(entry)
            return merged
    except Exception:
        pass
    return fallback


def _resolve_urls_and_version(spec: Mapping[str, Any]) -> tuple[tuple[int, int, int], str, str]:
    min_ver = _parse_version_tuple(str(spec.get("min_supported_version") or "")) or _DEFAULT_MIN_SUPPORTED_VERSION
    mainland = _DEFAULT_JLC_DOWNLOAD_URL
    international = _DEFAULT_EASYEDA_DOWNLOAD_URL
    sources = spec.get("sources")
    if isinstance(sources, list):
        for src in sources:
            if not isinstance(src, Mapping):
                continue
            url = str(src.get("url") or "").strip()
            region = str(src.get("region") or "").strip().lower()
            src_id = str(src.get("id") or "").strip().lower()
            if not url:
                continue
            if region == "mainland" or "lceda" in src_id:
                mainland = url
            elif region == "international" or "easyeda" in src_id:
                international = url
    return min_ver, mainland, international


_INITIAL_SPEC = load_lceda_tool_spec()
MIN_SUPPORTED_VERSION, JLC_DOWNLOAD_URL, EASYEDA_DOWNLOAD_URL = _resolve_urls_and_version(_INITIAL_SPEC)

Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]


def _run(command: Sequence[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, **kwargs)


def _candidate_binaries(
    platform_name: str,
    environ: Mapping[str, str],
    which: Which,
) -> list[tuple[str, Path]]:
    candidates: list[tuple[str, Path]] = []
    for env_key, dist in (("LCEDA_PRO_BINARY", "lceda-pro"), ("EASYEDA_PRO_BINARY", "easyeda-pro")):
        raw = environ.get(env_key, "").strip()
        if raw:
            candidates.append((dist, Path(raw).expanduser()))

    for dist in ("lceda-pro", "easyeda-pro"):
        names = [f"{dist}.exe", dist] if platform_name.startswith("win") else [dist]
        for name in names:
            found = which(name)
            if found:
                candidates.append((dist, Path(found)))

    if platform_name.startswith("win"):
        for var in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)", "LOCALAPPDATA"):
            root = environ.get(var, "").strip()
            if not root:
                continue
            base = Path(root) / "Programs" if var == "LOCALAPPDATA" else Path(root)
            candidates.append(("lceda-pro", base / "lceda-pro" / "lceda-pro.exe"))
            candidates.append(("lceda-pro", base / "LCEDA-Pro" / "lceda-pro.exe"))
            candidates.append(("easyeda-pro", base / "easyeda-pro" / "easyeda-pro.exe"))
            candidates.append(("easyeda-pro", base / "EasyEDA-Pro" / "easyeda-pro.exe"))
    elif platform_name == "darwin":
        candidates.append(("lceda-pro", Path("/Applications/LCEDA-Pro.app/Contents/MacOS/lceda-pro")))
        candidates.append(("easyeda-pro", Path("/Applications/EasyEDA-Pro.app/Contents/MacOS/easyeda-pro")))
    else:
        for dist in ("lceda-pro", "easyeda-pro"):
            candidates.append((dist, Path("/opt") / dist / dist))
            candidates.append((dist, Path("/usr/local/bin") / dist))

    unique: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for dist, path in candidates:
        key = os.path.normcase(str(path))
        if key not in seen:
            seen.add(key)
            unique.append((dist, path))
    return unique


def _build_install_guide(spec: Mapping[str, Any], mainland_url: str, international_url: str) -> dict[str, Any]:
    steps_raw = spec.get("install_guide_steps")
    steps = [str(item) for item in steps_raw if str(item).strip()] if isinstance(steps_raw, list) else list(_DEFAULT_INSTALL_GUIDE_STEPS)
    return {
        "source_registry_key": "desktop_tools.lceda_pro",
        "display_name": str(spec.get("display_name") or "嘉立创 EDA 专业版 (JLCEDA Pro)"),
        "verified_version": str(spec.get("verified_version") or "4.1.128"),
        "last_verified_date": str(spec.get("last_verified_date") or "2026-12-13"),
        "approx_installer_size_mb": str(spec.get("approx_installer_size_mb") or "200-400"),
        "recommended_mode": str(spec.get("recommended_mode") or "HALF_OFFLINE"),
        "login_required_for_design": bool(spec.get("login_required_for_design", False)),
        "login_required_for_order": bool(spec.get("login_required_for_order", True)),
        "domestic_download_note": str(
            spec.get("domestic_download_note")
            or "国内本土官网 CDN 直连，约 200-400MB 安装包在常规宽带下通常数十秒至 1-2 分钟即可下载完成。"
        ),
        "download_urls": {"mainland": mainland_url, "international": international_url},
        "steps": steps,
    }


def _explicit_install_prompt(spec: Mapping[str, Any] | None = None) -> str:
    size_mb = str((spec or {}).get("approx_installer_size_mb") or "200-400")
    return (
        "接下来要把你的方案变成可以直接送去工厂打样的真实电路板文件（.eprj3 和 Gerber），\n"
        "这需要电脑上额外安装一款免费的第三方桌面软件——【嘉立创 EDA 专业版】。\n"
        f"• 免费且体积较小：约 {size_mb} MB，国内官网 CDN 直连下载通常一两分钟内即可完成；\n"
        "• 画板免登录：安装后选【半离线模式】即可直接画板、查 DRC 和导出制造文件（仅最后点在线下单才需登录）。\n\n"
        "请问你需要现在去官方下载安装它吗？\n"
        "A. 需要——我把官方免费下载入口和 3 步安装指引发给你（装好后我再接管画板与检查）；\n"
        "B. 暂时不用——我们继续留在零安装模式，先把电路清单、引脚表和板面布局图定稿，以后真要打板再装。"
    )


def eda_status(
    *,
    platform_name: str | None = None,
    environ: Mapping[str, str] | None = None,
    which: Which = shutil.which,
    runner: Runner = _run,
) -> dict[str, Any]:
    """Read-only probe for local JLCEDA Pro / EasyEDA Pro CLI >= 4.1.70."""
    platform_name = platform_name or sys.platform
    environ = environ if environ is not None else os.environ
    spec = load_lceda_tool_spec()
    min_supported_version, mainland_url, international_url = _resolve_urls_and_version(spec)

    found_any: dict[str, Any] | None = None
    for dist, candidate in _candidate_binaries(platform_name, environ, which):
        if not candidate.is_file():
            continue
        version_text = ""
        version_tuple: tuple[int, int, int] | None = None
        cli_ok = False
        run_mode: str | None = None
        try:
            proc = runner(
                [str(candidate), "--help"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
            )
            combined = f"{proc.stdout or ''}\n{proc.stderr or ''}"
            version_tuple = _parse_version_tuple(combined)
            if version_tuple:
                version_text = ".".join(str(x) for x in version_tuple)
            cli_ok = proc.returncode == 0 or version_tuple is not None
        except Exception as exc:
            combined = str(exc)

        if cli_ok:
            try:
                mode_proc = runner(
                    [str(candidate), "mode", "query"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=10,
                )
                payload = json.loads((mode_proc.stdout or "{}").strip() or "{}")
                if isinstance(payload, dict):
                    val = payload.get("value") if isinstance(payload.get("value"), dict) else payload
                    if isinstance(val, dict) and isinstance(val.get("mode"), str):
                        run_mode = val["mode"]
            except Exception:
                run_mode = None

        meets_min = version_tuple is not None and version_tuple >= min_supported_version
        record = {
            "success": True,
            "installed": True,
            "ready": bool(cli_ok and meets_min),
            "distribution": dist,
            "executable": str(candidate),
            "version": version_text or None,
            "meets_min_version": meets_min,
            "min_supported_version": ".".join(str(x) for x in min_supported_version),
            "run_mode": run_mode,
        }
        if record["ready"]:
            return record
        if found_any is None:
            found_any = record

    install_guide = _build_install_guide(spec, mainland_url, international_url)
    if found_any is not None:
        found_any["reason"] = "version_below_4_1_70_or_cli_unavailable"
        found_any["download_urls"] = {"mainland": mainland_url, "international": international_url}
        found_any["install_guide"] = install_guide
        found_any["user_prompt"] = _explicit_install_prompt(spec)
        return found_any

    return {
        "success": True,
        "installed": False,
        "ready": False,
        "distribution": None,
        "executable": None,
        "version": None,
        "meets_min_version": False,
        "min_supported_version": ".".join(str(x) for x in min_supported_version),
        "run_mode": None,
        "reason": "lceda_pro_or_easyeda_pro_not_found",
        "download_urls": {"mainland": mainland_url, "international": international_url},
        "install_guide": install_guide,
        "user_prompt": _explicit_install_prompt(spec),
    }


def copilot_status(
    *,
    environ: Mapping[str, str] | None = None,
    which: Which = shutil.which,
) -> dict[str, Any]:
    """Discover optional external high-precision routing engine configuration without leaking secrets."""
    environ = environ if environ is not None else os.environ
    cmd_env = environ.get("CHATMAKER_PCB_COPILOT_CMD", "").strip()
    cfg_env = environ.get("CHATMAKER_PCB_COPILOT_CONFIG", "").strip()

    configured = False
    mode = "not_configured"
    details: dict[str, Any] = {}
    if cmd_env:
        configured = True
        mode = "env_command"
        details["command_configured"] = True
    elif cfg_env:
        cfg_path = Path(cfg_env).expanduser()
        if cfg_path.is_file():
            try:
                raw = json.loads(cfg_path.read_text(encoding="utf-8"))
                if isinstance(raw, dict) and raw.get("command"):
                    configured = True
                    mode = "config_file"
                    details["config_path"] = str(cfg_path)
                    details["engine_name"] = str(raw.get("engine_name") or "custom-copilot")
            except Exception as exc:
                details["config_error"] = f"{type(exc).__name__}: {exc}"
        else:
            details["config_missing"] = str(cfg_path)

    detected_cli = [tool for tool in ("codex", "claude") if which(tool)]
    return {
        "success": True,
        "configured": configured,
        "mode": mode,
        "details": details,
        "detected_host_clis": detected_cli,
        "recommended_setup": {
            "summary": "日常教学与基础板卡无需额外代理；若要委托外部高精度 AI 引擎做无头 0-DRC 精修布线，可配置环境变量或 JSON 配置文件。",
            "env_var": "CHATMAKER_PCB_COPILOT_CMD",
            "config_env_var": "CHATMAKER_PCB_COPILOT_CONFIG",
            "recommended_software": [
                "OpenAI Codex CLI（适合长程无头几何布线与 0-DRC 迭代）",
                "Claude Code CLI（适合原理图与规则审查协同）",
            ],
            "reference": "skills/chatpcb/references/optional-copilot-engine.md",
        },
    }


def _probe_live_user_info(executable: str, runner: Runner) -> dict[str, Any] | None:
    """Query currently logged-in JLCEDA user via a read-only session check if an editor is open."""
    try:
        sess = runner(
            [executable, "session", "list"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        sess_data = json.loads((sess.stdout or "{}").strip() or "{}")
        sessions = sess_data.get("value") if isinstance(sess_data, dict) else None
        if not isinstance(sessions, list):
            return None
        alive = next((s for s in sessions if isinstance(s, dict) and s.get("status") == "alive" and s.get("sessionId")), None)
        if not alive:
            return None
        inv = runner(
            [
                executable,
                "invoke",
                "--session",
                str(alive["sessionId"]),
                "--code",
                "return eda.sys_Environment.getUserInfo();",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        inv_data = json.loads((inv.stdout or "{}").strip() or "{}")
        val = inv_data.get("value") if isinstance(inv_data, dict) else None
        return val if isinstance(val, dict) else None
    except Exception:
        return None


def order_preflight(
    request: dict[str, Any],
    *,
    eda_probe: dict[str, Any] | None = None,
    runner: Runner = _run,
) -> dict[str, Any]:
    """Four-step pre-order safety gate (never auto-pays; honestly declares balance API gap)."""
    eda = eda_probe if eda_probe is not None else eda_status(runner=runner)
    order_confirmed = bool(request.get("order_confirmed", False))
    user_info = request.get("user_info") if isinstance(request.get("user_info"), dict) else None

    blockers: list[dict[str, str]] = []
    # Step 1: 嘉立创 EDA 专业版安装检查
    if not eda.get("ready"):
        blockers.append({
            "step": "1_eda_installed",
            "message": "本机未检测到可用的嘉立创 EDA 专业版（需 >= v4.1.70），无法生成在线下单页。",
            "action": "请先征得用户同意后引导至官方下载页安装，或继续停留在 L1 零安装规划模式。",
        })

    # Step 2: 登录与在线模式检查
    if eda.get("ready") and user_info is None and eda.get("executable"):
        user_info = _probe_live_user_info(str(eda["executable"]), runner)

    run_mode = str(eda.get("run_mode") or "").upper()
    if run_mode == "OFFLINE":
        blockers.append({
            "step": "2_eda_login_and_mode",
            "message": "嘉立创 EDA 当前处于纯离线（OFFLINE）模式，无法获取在线下单页。",
            "action": "请切换到 HALF_OFFLINE 或 ONLINE 模式并登录嘉立创账号。",
        })

    logged_in = bool(
        isinstance(user_info, dict)
        and (str(user_info.get("customerCode") or "").strip() or str(user_info.get("username") or "").strip())
    )
    if eda.get("ready") and not logged_in:
        blockers.append({
            "step": "2_eda_login_and_mode",
            "message": "尚未检测到已登录的嘉立创账号信息（customerCode / username 为空），或尚未打开客户端窗口。",
            "action": "请先打开嘉立创 EDA 专业版并登录您的嘉立创账号后重试。",
        })

    # Step 3: 生产文件独立成本/尺寸风险核查 + 诚实声明余额接口边界
    gerber_audit: dict[str, Any] | None = None
    bom_cpl_audit: dict[str, Any] | None = None
    if request.get("gerber_path"):
        gerber_audit = audit_gerber(Path(str(request["gerber_path"])))
        if not gerber_audit.get("success"):
            blockers.append({
                "step": "3_fab_audit",
                "message": "Gerber/钻孔独立核验存在错误（如板框未闭合、缺层或钻孔越界），严禁直接送单。",
                "action": "先修复 gerber_audit 报告中的 errors 并重新导出验证。",
            })
    if request.get("bom_path"):
        board_size = None
        if gerber_audit and isinstance(gerber_audit.get("board_size_mm"), dict):
            board_size = gerber_audit["board_size_mm"]
        bom_cpl_audit = audit_bom_cpl(
            Path(str(request["bom_path"])),
            Path(str(request["cpl_path"])) if request.get("cpl_path") else None,
            board_size_mm=board_size,
            hand_solder=bool(request.get("hand_solder", False)),
        )
        if not bom_cpl_audit.get("success"):
            blockers.append({
                "step": "3_fab_audit",
                "message": "BOM 与贴片坐标独立核验未通过（位号不一致或坐标越界），严禁送单。",
                "action": "先修复 bom_cpl_audit 报告中的 errors。",
            })

    # Step 4: 用户明确授权打开下单页
    if not order_confirmed:
        blockers.append({
            "step": "4_user_authorization",
            "message": "尚未获得用户明确的“生成并打开嘉立创下单页”授权（order_confirmed=false）。",
            "action": "请先向用户汇报尺寸/免费券风险、扩展库估算换料费以及余额不可直查提示，得到确认后再继续。",
        })

    ready_to_open = len(blockers) == 0
    return {
        "success": True,
        "ready_to_open_order_page": ready_to_open,
        "status": "ready_to_open_order_page" if ready_to_open else "blocked",
        "step_1_eda": {
            "installed": bool(eda.get("installed")),
            "ready": bool(eda.get("ready")),
            "version": eda.get("version"),
            "run_mode": eda.get("run_mode"),
        },
        "step_2_account": {
            "logged_in": logged_in,
            "username": user_info.get("username") if isinstance(user_info, dict) else None,
            "customer_code": user_info.get("customerCode") if isinstance(user_info, dict) else None,
        },
        "step_3_cost_and_balance": {
            "balance_checked": False,
            "coupon_count_checked": False,
            "balance_notice": "嘉立创 EDA 官方客户端 API 不开放账户余额与免费券余量查询，打开下单页后请您亲眼核对真实余额、免费券与总价。",
            "gerber_audit": gerber_audit,
            "bom_cpl_audit": bom_cpl_audit,
        },
        "step_4_authorization": {
            "order_confirmed": order_confirmed,
            "auto_pay_supported": False,
            "order_api_contract": {
                "pcb_url_method": "eda.pcb_ManufactureData.getPcbOrderUrl()",
                "smt_url_method": "eda.pcb_ManufactureData.getSmtComponentsOrderUrl()",
                "behavior": "仅上传资料并返回已预填的嘉立创下单页 URL，绝不自动扣款付款。",
            },
        },
        "blockers": blockers,
    }
