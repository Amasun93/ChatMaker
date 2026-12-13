"""Read-only WeChat DevTools detection, user-gated installer, and CLI preview wrapper."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any, Callable, Mapping, Sequence

from chatmaker.installers import downloads


_DEFAULT_DISPLAY_NAME = "微信开发者工具 (WeChat DevTools)"
_DEFAULT_WINGET_ID = "Tencent.WeixinDevTools"
_DEFAULT_DOWNLOAD_PAGE = "https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html"
_DEFAULT_DIRECT_WIN64 = (
    "https://dldir1v6.qq.com/WechatWebDev/release/be1ec64cf6184b0fa64091919793f068/"
    "wechat_devtools_2.02.2612010_win32_x64.exe"
)
_DEFAULT_INSTALL_GUIDE_STEPS = [
    "首次使用本地预览前先征求用户同意，再通过官方 winget 包或官方直链下载安装。",
    "打开微信开发者工具并用微信扫码登录；原型期可选「测试号」获取 wx 开头的 AppID（勿填 gh_ 原始 ID）。",
    "进入顶部菜单【设置 → 安全设置】，开启「服务端口」，ChatMini 即可自动打开项目与生成手机预览二维码。",
    "正式对外上线前再前往 mp.weixin.qq.com 用未绑定过微信生态的新邮箱注册正式小程序并完成 ICP 备案。",
]

Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]
Exists = Callable[[Path], bool]


def _run(command: Sequence[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, **kwargs)


def load_wechat_devtools_spec() -> dict[str, Any]:
    """Load maintained WeChat DevTools source metadata from runtime_sources.json."""
    fallback: dict[str, Any] = {
        "display_name": _DEFAULT_DISPLAY_NAME,
        "winget_package_id": _DEFAULT_WINGET_ID,
        "min_supported_version": "1.06.0",
        "verified_version": "2.02.2612010",
        "last_verified_date": "2026-12-13",
        "approx_installer_size_mb": "200-230",
        "login_required_for_preview": True,
        "service_port_required_for_cli": True,
        "domestic_download_note": "腾讯官方 CDN 直连（含 winget 官方包 Tencent.WeixinDevTools），约 200-230MB。",
        "install_guide_steps": list(_DEFAULT_INSTALL_GUIDE_STEPS),
        "sources": [
            {
                "id": "wechat-devtools-official-page",
                "kind": "domestic_official",
                "region": "mainland",
                "url": _DEFAULT_DOWNLOAD_PAGE,
            },
            {
                "id": "wechat-devtools-win-x64-direct",
                "kind": "domestic_official",
                "region": "mainland",
                "url": _DEFAULT_DIRECT_WIN64,
            },
        ],
    }
    try:
        registry = downloads.load_runtime_sources()
        desktop = registry.get("desktop_tools")
        entry = desktop.get("wechat_devtools") if isinstance(desktop, dict) else None
        if isinstance(entry, dict):
            merged = dict(fallback)
            merged.update(entry)
            return merged
    except Exception:
        pass
    return fallback


def _candidate_cli_paths(
    platform_name: str,
    environ: Mapping[str, str],
    which: Which,
) -> list[Path]:
    candidates: list[Path] = []
    env_cli = environ.get("WECHAT_DEVTOOLS_CLI", "").strip()
    if env_cli:
        candidates.append(Path(env_cli).expanduser())

    if platform_name.startswith("win"):
        for cmd in ("cli.bat", "wechatidecli.cmd"):
            found = which(cmd)
            if found:
                candidates.append(Path(found))
        roots: list[Path] = []
        for var in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)", "LOCALAPPDATA"):
            raw = environ.get(var, "").strip()
            if not raw:
                continue
            base = Path(raw) / "Programs" if var == "LOCALAPPDATA" else Path(raw)
            roots.append(base)
        roots.extend([Path("D:/Program Home"), Path("C:/Program Files (x86)"), Path("C:/Program Files")])
        folder_names = (
            "微信开发者工具",
            "微信web开发者工具",
            "WeChatDevTools",
            "Tencent/微信web开发者工具",
            "Tencent/微信开发者工具",
        )
        for root in roots:
            for folder in folder_names:
                candidates.append(root / folder / "cli.bat")
                candidates.append(root / folder / "wechatidecli.cmd")
    elif platform_name == "darwin":
        for cmd in ("wechatide", "wechat-devtools-cli"):
            found = which(cmd)
            if found:
                candidates.append(Path(found))
        candidates.append(Path("/Applications/wechatwebdevtools.app/Contents/MacOS/cli"))
    else:
        for cmd in ("wechat-devtools-cli", "wechatide"):
            found = which(cmd)
            if found:
                candidates.append(Path(found))

    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        key = os.path.normcase(str(path))
        if key not in seen:
            seen.add(key)
            unique.append(path)
    return unique


def _build_install_guide(spec: Mapping[str, Any]) -> dict[str, Any]:
    steps_raw = spec.get("install_guide_steps")
    steps = (
        [str(item) for item in steps_raw if str(item).strip()]
        if isinstance(steps_raw, list)
        else list(_DEFAULT_INSTALL_GUIDE_STEPS)
    )
    return {
        "source_registry_key": "desktop_tools.wechat_devtools",
        "display_name": str(spec.get("display_name") or _DEFAULT_DISPLAY_NAME),
        "winget_package_id": str(spec.get("winget_package_id") or _DEFAULT_WINGET_ID),
        "verified_version": str(spec.get("verified_version") or "2.02.2612010"),
        "approx_installer_size_mb": str(spec.get("approx_installer_size_mb") or "200-230"),
        "login_required_for_preview": bool(spec.get("login_required_for_preview", True)),
        "service_port_required_for_cli": bool(spec.get("service_port_required_for_cli", True)),
        "domestic_download_note": str(spec.get("domestic_download_note") or ""),
        "sources": list(spec.get("sources") or []),
        "steps": steps,
    }


def devtools_status(
    *,
    platform_name: str | None = None,
    environ: Mapping[str, str] | None = None,
    which: Which | None = None,
    exists: Exists | None = None,
) -> dict[str, Any]:
    """Read-only probe for local WeChat DevTools CLI and desktop binary."""
    plat = platform_name or sys.platform
    env = os.environ if environ is None else environ
    which_fn = shutil.which if which is None else which
    exists_fn = (lambda path: path.is_file()) if exists is None else exists
    spec = load_wechat_devtools_spec()
    guide = _build_install_guide(spec)

    cli_path: Path | None = None
    exe_path: Path | None = None
    for candidate in _candidate_cli_paths(plat, env, which_fn):
        if exists_fn(candidate):
            cli_path = candidate
            if plat.startswith("win"):
                maybe_exe = candidate.parent / "微信开发者工具.exe"
                if exists_fn(maybe_exe):
                    exe_path = maybe_exe
            break

    if cli_path is not None:
        return {
            "success": True,
            "ready": True,
            "cli_path": str(cli_path),
            "exe_path": str(exe_path) if exe_path is not None else None,
            "install_dir": str(cli_path.parent),
            "install_guide": guide,
            "next_steps": [
                "打开微信开发者工具并用微信扫码登录。",
                "在【设置 → 安全设置】中打开「服务端口」，即可用 ChatMini 自动打开工程和生成手机预览二维码。",
            ],
        }

    return {
        "success": True,
        "ready": False,
        "cli_path": None,
        "exe_path": None,
        "install_dir": None,
        "install_guide": guide,
        "user_prompt": (
            "本机尚未检测到「微信开发者工具」。我可以先帮你离线生成全部小程序代码并完成静态检查；"
            "如果需要在电脑上实时预览或手机扫码调试，是否需要我为你自动下载安装「微信开发者工具」（约 200-230MB，腾讯官方安装包）？"
        ),
    }


def install_devtools(
    *,
    confirmed: bool = False,
    install_dir: str | None = None,
    platform_name: str | None = None,
    environ: Mapping[str, str] | None = None,
    which: Which | None = None,
    runner: Runner | None = None,
    exists: Exists | None = None,
) -> dict[str, Any]:
    """Install WeChat DevTools only after explicit user confirmation."""
    plat = platform_name or sys.platform
    env = os.environ if environ is None else environ
    which_fn = shutil.which if which is None else which
    run_fn = _run if runner is None else runner
    exists_fn = (lambda path: path.is_file()) if exists is None else exists

    current = devtools_status(platform_name=plat, environ=env, which=which_fn, exists=exists_fn)
    if current["ready"]:
        return {
            "success": True,
            "status": "already_installed",
            "ready": True,
            "cli_path": current["cli_path"],
            "install_dir": current["install_dir"],
        }

    spec = load_wechat_devtools_spec()
    guide = _build_install_guide(spec)
    winget_id = str(spec.get("winget_package_id") or _DEFAULT_WINGET_ID)
    command = [
        "winget",
        "install",
        "--id",
        winget_id,
        "--exact",
        "--accept-package-agreements",
        "--accept-source-agreements",
        "--silent",
    ]
    if install_dir and str(install_dir).strip():
        command.extend(["--location", str(install_dir).strip()])

    if confirmed is not True:
        return {
            "success": False,
            "status": "confirmation_required",
            "confirmed": False,
            "ready": False,
            "command_preview": command if plat.startswith("win") else None,
            "install_guide": guide,
            "user_prompt": (
                "安装第三方软件前需先确认：是否允许安装「微信开发者工具」（腾讯官方免费软件，约 200-230MB）？"
                "确认后请带 confirmed=true 重新执行；若不安装，仍可先使用纯代码生成与静态检查。"
            ),
        }

    if not plat.startswith("win") or not which_fn("winget"):
        return {
            "success": False,
            "status": "manual_install_required",
            "confirmed": True,
            "ready": False,
            "install_guide": guide,
            "detail": "当前系统未检测到可用的 Windows winget 自动安装器，请从官方页面手动下载安装。",
        }

    proc = run_fn(command, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return {
            "success": False,
            "status": "install_failed",
            "confirmed": True,
            "returncode": proc.returncode,
            "stdout": (proc.stdout or "").strip(),
            "stderr": (proc.stderr or "").strip(),
            "install_guide": guide,
        }

    after = devtools_status(platform_name=plat, environ=env, which=which_fn, exists=exists_fn)
    return {
        "success": True,
        "status": "installed" if after["ready"] else "installed_pending_rescan",
        "confirmed": True,
        "ready": after["ready"],
        "cli_path": after["cli_path"],
        "install_dir": after["install_dir"],
        "install_guide": guide,
    }


def run_devtools_cli(
    action: str,
    project_path: Path,
    *,
    output_qr_path: Path | None = None,
    platform_name: str | None = None,
    environ: Mapping[str, str] | None = None,
    which: Which | None = None,
    runner: Runner | None = None,
    exists: Exists | None = None,
) -> dict[str, Any]:
    """Invoke WeChat DevTools CLI (`open` or `preview`) and translate common beginner blockers."""
    normalized = action.strip().lower()
    if normalized not in {"open", "preview"}:
        raise ValueError(f"unsupported_cli_action:{action}")

    status = devtools_status(platform_name=platform_name, environ=environ, which=which, exists=exists)
    if not status["ready"] or not status["cli_path"]:
        return {
            "success": False,
            "error": "devtools_not_installed",
            "status": status,
        }

    resolved_project = Path(project_path).expanduser().resolve()
    if not resolved_project.is_dir():
        return {
            "success": False,
            "error": "project_directory_missing",
            "project_path": str(resolved_project),
        }

    command = [status["cli_path"], normalized, "--project", str(resolved_project)]
    if normalized == "preview" and output_qr_path is not None:
        qr_target = Path(output_qr_path).expanduser().resolve()
        qr_target.parent.mkdir(parents=True, exist_ok=True)
        command.extend(["--qr-format", "image", "--qr-output", str(qr_target)])

    run_fn = _run if runner is None else runner
    proc = run_fn(command, capture_output=True, text=True, check=False)
    combined_output = "\n".join(part for part in ((proc.stdout or "").strip(), (proc.stderr or "").strip()) if part)
    lowered = combined_output.lower()

    if proc.returncode == 0:
        return {
            "success": True,
            "action": normalized,
            "project_path": str(resolved_project),
            "cli_path": status["cli_path"],
            "qr_output_path": str(output_qr_path.resolve()) if output_qr_path is not None and normalized == "preview" else None,
            "output": combined_output,
        }

    hint = "请确认微信开发者工具已启动并扫码登录，且在【设置 → 安全设置】中打开了「服务端口」。"
    if "port" in lowered or "service" in lowered or "服务端口" in combined_output:
        hint = "检测到服务端口未开启或连接被拒绝：请打开微信开发者工具 → 顶部菜单【设置 → 安全设置】→ 打开「服务端口」后重试。"
    elif "login" in lowered or "登录" in combined_output:
        hint = "请先打开微信开发者工具并完成微信扫码登录，再执行预览或打开项目。"

    return {
        "success": False,
        "action": normalized,
        "error": "devtools_cli_failed",
        "returncode": proc.returncode,
        "output": combined_output,
        "beginner_hint": hint,
    }
