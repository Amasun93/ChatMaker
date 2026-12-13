"""Offline static audit for WeChat Mini Program projects."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any


_SECRET_ASSIGN_RE = re.compile(
    r"(?i)(?:app_?secret|secret_?key|wx_?secret)\s*[:=]\s*[\"']([A-Za-z0-9_-]{16,})[\"']"
)
_VALID_WX_APPID_RE = re.compile(r"^wx[0-9a-fA-F]{16}$")
_TAG_RE = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9-]*)([^>]*)>")
_VOID_OR_SELF_TAGS = {"input", "image", "icon", "progress", "slider", "switch", "import", "include"}


def _check_wxml_balance(wxml_path: Path) -> list[str]:
    text = wxml_path.read_text(encoding="utf-8")
    # Strip WXML comments before tag matching.
    cleaned = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    stack: list[str] = []
    errors: list[str] = []
    for match in _TAG_RE.finditer(cleaned):
        is_close, tag, attrs = match.groups()
        tag_lower = tag.lower()
        self_closing = attrs.rstrip().endswith("/") or tag_lower in _VOID_OR_SELF_TAGS
        if is_close:
            if not stack:
                errors.append(f"{wxml_path.name}: 多余闭合标签 </{tag}>")
                break
            top = stack.pop()
            if top != tag_lower:
                errors.append(f"{wxml_path.name}: 标签未按顺序闭合 (<{top}> 遇到 </{tag}>)")
                break
        elif not self_closing:
            stack.append(tag_lower)
    if stack and not errors:
        errors.append(f"{wxml_path.name}: 存在未闭合标签 <{stack[-1]}>")
    return errors


def audit_project(project_dir: Path) -> dict[str, Any]:
    """Run offline structural, AppID, secret-leak, permission, and WXML audits."""
    root = Path(project_dir).expanduser().resolve()
    blockers: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}

    if not root.is_dir():
        return {
            "success": False,
            "project_dir": str(root),
            "blockers": [f"目录不存在: {root}"],
            "warnings": [],
            "checks": {},
        }

    for required in ("project.config.json", "app.json", "app.js"):
        if not (root / required).is_file():
            blockers.append(f"缺少核心文件: {required}")

    # Parse all JSON files.
    json_files = sorted(root.rglob("*.json"))
    parsed_json: dict[str, Any] = {}
    for jf in json_files:
        rel = jf.relative_to(root).as_posix()
        try:
            parsed_json[rel] = json.loads(jf.read_text(encoding="utf-8"))
        except Exception as exc:
            blockers.append(f"JSON 语法错误 ({rel}): {exc}")

    # Check AppID in project.config.json.
    proj_cfg = parsed_json.get("project.config.json")
    if isinstance(proj_cfg, dict):
        appid = str(proj_cfg.get("appid") or "").strip()
        checks["appid"] = appid
        if not appid:
            blockers.append("project.config.json 缺少 appid 字段（原型可用 touristappid 占位）。")
        elif appid.startswith("gh_"):
            blockers.append(
                f"project.config.json 的 appid 误填了 gh_ 原始 ID (`{appid}`)，请换成 wx 开头的 18 位 AppID 或 touristappid。"
            )
        elif appid == "touristappid":
            warnings.append("当前使用 touristappid 占位（游客模式无法使用蓝牙与真机预览，切换成测试号或正式 wx AppID 即可）。")
        elif not _VALID_WX_APPID_RE.match(appid):
            blockers.append(f"project.config.json 的 appid 格式异常: `{appid}`（应为 wx + 16 位十六进制）。")

    # Check pages exist.
    app_cfg = parsed_json.get("app.json")
    if isinstance(app_cfg, dict):
        pages = app_cfg.get("pages")
        if not isinstance(pages, list) or not pages:
            blockers.append("app.json 缺少非空 pages 数组。")
        else:
            missing_pages: list[str] = []
            for page in pages:
                page_str = str(page).strip().lstrip("/")
                if not (root / f"{page_str}.wxml").is_file() or not (root / f"{page_str}.js").is_file():
                    missing_pages.append(page_str)
            if missing_pages:
                blockers.append(f"app.json 注册的页面缺少 .wxml 或 .js 文件: {', '.join(missing_pages)}")
            checks["pages_count"] = len(pages)

    # Scan code files for secret leaks, location API declarations, and WXML balance.
    uses_location = False
    uses_ble = False
    code_files = sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".js", ".ts", ".json", ".wxml", ".wxss"}
    )
    for path in code_files:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        secret_match = _SECRET_ASSIGN_RE.search(text)
        if secret_match:
            blockers.append(f"检测到疑似硬编码 AppSecret/密钥 ({rel})，严禁写入小程序前端代码！")
        if "wx.getLocation" in text or "wx.onLocationChange" in text:
            uses_location = True
        if "wx.openBluetoothAdapter" in text or "wx.createBLEConnection" in text:
            uses_ble = True
        if path.suffix.lower() == ".wxml":
            blockers.extend(_check_wxml_balance(path))

    if uses_location and isinstance(app_cfg, dict):
        priv_infos = app_cfg.get("requiredPrivateInfos") or []
        perms = app_cfg.get("permission") or {}
        if "getLocation" not in priv_infos and "onLocationChange" not in priv_infos:
            blockers.append("代码调用了定位接口 (wx.getLocation/onLocationChange)，但 app.json 未声明 requiredPrivateInfos。")
        if not isinstance(perms, dict) or "scope.userLocation" not in perms:
            blockers.append("代码调用了定位接口，但 app.json 未声明 permission['scope.userLocation']。")

    if uses_ble:
        warnings.append("工程包含蓝牙 BLE 调用：Android 真机调试时请确保系统蓝牙和位置信息开关同时打开。")

    checks["uses_location"] = uses_location
    checks["uses_ble"] = uses_ble

    return {
        "success": len(blockers) == 0,
        "project_dir": str(root),
        "blockers": blockers,
        "warnings": warnings,
        "checks": checks,
    }
