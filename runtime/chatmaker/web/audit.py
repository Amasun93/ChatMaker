"""Independent static structure, inline JS syntax, and craft audit for ChatWeb HTML files."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any, Callable

from ..cli_json import load_json_object


_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.IGNORECASE | re.DOTALL)
_EXTERNAL_CDN_RE = re.compile(
    r"https?://(?:cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|cdn\.tailwindcss\.com)",
    re.IGNORECASE,
)
_TRANSITION_ALL_RE = re.compile(r"transition\s*:\s*all\b", re.IGNORECASE)
_SCALE_ZERO_RE = re.compile(r"scale\(\s*0(?:\.0+)?\s*\)", re.IGNORECASE)

Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]


def _run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, **kwargs)


@dataclass(frozen=True)
class AuditFinding:
    code: str
    message: str


def _check_inline_scripts(
    html_text: str,
    *,
    which: Which,
    runner: Runner,
) -> tuple[str, list[AuditFinding]]:
    scripts: list[str] = []
    for attrs, body in _SCRIPT_RE.findall(html_text):
        if re.search(r"\bsrc\s*=", attrs, re.IGNORECASE):
            continue
        if body.strip():
            scripts.append(body)

    if not scripts:
        return "no_inline_script", []

    node_bin = which("node")
    if not node_bin:
        return "skipped_no_node", []

    errors: list[AuditFinding] = []
    with tempfile.TemporaryDirectory() as tmp_dir:
        for index, script in enumerate(scripts, start=1):
            js_file = Path(tmp_dir) / f"inline_{index}.mjs"
            js_file.write_text(script, encoding="utf-8")
            proc = runner(
                [node_bin, "--check", str(js_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
            )
            if proc.returncode != 0:
                detail = (proc.stderr or proc.stdout or "syntax error").strip().splitlines()[0][:240]
                errors.append(
                    AuditFinding(
                        code="INLINE_JS_SYNTAX_ERROR",
                        message=f"第 {index} 段内联脚本语法错误：{detail}",
                    )
                )
    return ("failed" if errors else "passed"), errors


def audit_html_file(
    path: Path,
    *,
    kind: str | None = None,
    which: Which = shutil.which,
    runner: Runner = _run,
) -> dict[str, Any]:
    """Audit a single-file ChatWeb HTML artifact without trusting LLM self-claims."""
    target = Path(path).expanduser().resolve()
    errors: list[AuditFinding] = []
    warnings: list[AuditFinding] = []

    if not target.is_file():
        errors.append(AuditFinding("FILE_NOT_FOUND", f"HTML 文件不存在：{target}"))
        return {
            "success": False,
            "path": str(target),
            "errors": [asdict(e) for e in errors],
            "warnings": [],
            "craft_checks": {},
            "evidence": {
                "static_audit": "failed",
                "js_syntax_checked": "not_run",
                "browser_interaction": "unverified",
                "physical_effect": "unverified",
            },
        }

    try:
        text = target.read_text(encoding="utf-8")
    except UnicodeError as exc:
        errors.append(AuditFinding("INVALID_UTF8", f"文件不是有效的 UTF-8 编码：{exc}"))
        return {
            "success": False,
            "path": str(target),
            "errors": [asdict(e) for e in errors],
            "warnings": [],
            "craft_checks": {},
            "evidence": {
                "static_audit": "failed",
                "js_syntax_checked": "not_run",
                "browser_interaction": "unverified",
                "physical_effect": "unverified",
            },
        }

    lower = text.casefold()
    if "<!doctype html>" not in lower:
        errors.append(AuditFinding("MISSING_DOCTYPE", "缺少 <!doctype html> 声明。"))
    if "<meta" not in lower or "viewport" not in lower:
        errors.append(AuditFinding("MISSING_VIEWPORT", "缺少响应式 <meta name=\"viewport\">，手机端会缩放错乱。"))
    if not re.search(r"<html\b[^>]*\blang=", text, re.IGNORECASE):
        warnings.append(AuditFinding("MISSING_HTML_LANG", "建议在 <html> 上标注 lang=\"zh-CN\" 或 lang=\"zh-Hans\"。"))

    js_status, js_errors = _check_inline_scripts(text, which=which, runner=runner)
    errors.extend(js_errors)

    # Emil / unslop craft checks
    has_transition_all = bool(_TRANSITION_ALL_RE.search(text))
    has_scale_zero = bool(_SCALE_ZERO_RE.search(text))
    has_reduced_motion = "prefers-reduced-motion" in lower
    has_active_press = ":active" in lower
    has_numeric_display = ("<output" in lower) or ("count" in lower) or ("score" in lower)
    has_tabular_nums = "tabular-nums" in lower
    has_external_cdn = bool(_EXTERNAL_CDN_RE.search(text))

    if has_transition_all:
        warnings.append(AuditFinding("TRANSITION_ALL_FORBIDDEN", "检测到 transition: all，应改为明确动画属性（如 transform、opacity）。"))
    if has_scale_zero:
        warnings.append(AuditFinding("SCALE_ZERO_ENTRY", "检测到 scale(0) 缩放，建议改用 scale(0.95) + opacity: 0 起步。"))
    if not has_reduced_motion:
        warnings.append(AuditFinding("MISSING_REDUCED_MOTION", "缺少 @media (prefers-reduced-motion: reduce) 无障碍降级规则。"))
    if not has_active_press:
        warnings.append(AuditFinding("MISSING_ACTIVE_PRESS_FEEDBACK", "未检测到 :active 按压反馈样式（推荐 transform: scale(0.97)）。"))
    if has_numeric_display and not has_tabular_nums:
        warnings.append(AuditFinding("MISSING_TABULAR_NUMS", "页面含动态数字显示，建议加 font-variant-numeric: tabular-nums 防止跳位。"))
    if has_external_cdn:
        warnings.append(AuditFinding("EXTERNAL_CDN_DEPENDENCY", "检测到外部公共 CDN URL，校园内网或离线环境下可能加载失败。"))

    # Hardware simulation honesty gate
    is_hardware = kind == "hardware-interface" or ('data-mode="simulation"' in lower)
    if is_hardware:
        if "模拟" not in text:
            errors.append(AuditFinding("MISSING_SIMULATION_LABEL", "硬件控制台页面必须在可见区域明确标出“模拟”提示。"))
        if ("disconnected" not in lower) and ("未连接" not in text):
            errors.append(AuditFinding("MISSING_DISCONNECTED_STATE", "硬件控制台页面必须具备明确的初始未连接（disconnected）状态。"))

    craft_checks = {
        "has_doctype": "<!doctype html>" in lower,
        "has_viewport": "<meta" in lower and "viewport" in lower,
        "has_reduced_motion": has_reduced_motion,
        "has_active_press": has_active_press,
        "has_tabular_nums": has_tabular_nums,
        "transition_all_detected": has_transition_all,
        "scale_zero_detected": has_scale_zero,
        "external_cdn_detected": has_external_cdn,
    }

    passed = len(errors) == 0
    return {
        "success": passed,
        "path": str(target),
        "bytes": len(text.encode("utf-8")),
        "errors": [asdict(e) for e in errors],
        "warnings": [asdict(w) for w in warnings],
        "craft_checks": craft_checks,
        "evidence": {
            "static_audit": "passed" if passed else "failed",
            "js_syntax_checked": js_status,
            "browser_interaction": "unverified",
            "physical_effect": "unverified" if is_hardware else "not_applicable",
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit one single-file ChatWeb HTML output.")
    parser.add_argument("--file", default=None, help="HTML file path to audit.")
    parser.add_argument("--kind", default=None, choices=("classroom-tool", "hardware-interface", "mini-game"))
    parser.add_argument("--request-json", default=None, help="Optional JSON request object or '-' for stdin.")
    parser.add_argument("--request-file", default=None, help="Optional UTF-8 JSON request file path.")
    args = parser.parse_args(argv)

    try:
        if args.file:
            target = Path(args.file)
            kind = args.kind
        else:
            req = load_json_object(inline_json=args.request_json, file_path=args.request_file)
            target = Path(str(req.get("file") or req.get("path") or ""))
            kind = req.get("kind") or args.kind
        result = audit_html_file(target, kind=kind)
    except Exception as exc:
        result = {
            "success": False,
            "error": "web_audit_request_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
