from __future__ import annotations

import re
from pathlib import Path

_QUIZ_REQUEST_HINTS = ("选择题", "答题", "测验", "考试", "抽认卡", "quiz", "flashcard")
_EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)
_RADIO_INPUT_RE = re.compile(r'<input[^>]+type\s*=\s*["\']?radio', re.IGNORECASE)
_OPTION_PAIR_RE = re.compile(r"(?:^|\n|\>)\s*[A-D][\.、\)]\s*\S+", re.MULTILINE)


def check_anti_quiz_framing(kind: str, prompt: str, html_text: str = "") -> dict[str, object]:
    """Detect whether an interactive mini-game regressed into a generic quiz/flashcard shell."""
    if kind != "mini-game":
        return {"passed": True, "violations": []}

    prompt_low = prompt.lower()
    if any(hint in prompt_low for hint in _QUIZ_REQUEST_HINTS):
        return {"passed": True, "violations": []}

    violations: list[str] = []
    if _RADIO_INPUT_RE.search(html_text):
        violations.append("quiz_radio_options_detected")
    option_matches = _OPTION_PAIR_RE.findall(html_text)
    if len(option_matches) >= 3 and "window.__CM__" not in html_text:
        violations.append("abcd_multiple_choice_shell_without_rules_kernel")
    if ("下一题" in html_text or "提交答案" in html_text) and "window.__CM__" not in html_text:
        violations.append("quiz_next_question_stepper_detected")

    return {"passed": not violations, "violations": violations}


def _try_playwright_smoke(html_path: Path, *, kind: str) -> tuple[str, str]:
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except Exception:
        return "unverified", "playwright_unavailable"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                console_errors: list[str] = []
                page.on("pageerror", lambda err: console_errors.append(str(err)))
                page.goto(html_path.resolve().as_uri(), wait_until="load")

                if kind == "mini-game":
                    has_hook = page.evaluate("() => Boolean(window.__CM__)")
                    if not has_hook:
                        return "failed", "missing_window_cm_hook"
                    res = page.evaluate(
                        """() => {
                            const st0 = window.__CM__.reset(1);
                            const actions = window.__CM__.legalActions();
                            const act = actions.find((a) => a !== 'tick' && a !== 'mismatch') || actions[0];
                            const st1 = window.__CM__.step(act);
                            return { st0, st1 };
                        }"""
                    )
                    if res["st0"]["phase"] not in ("playing", "hit"):
                        return "failed", "reset_did_not_enter_playing_phase"
                else:
                    btn = page.locator("#primary").first
                    if btn.count() > 0:
                        btn.click()

                if console_errors:
                    return "failed", f"pageerror:{console_errors[0]}"
                return "verified", "playwright_chromium_passed"
            finally:
                browser.close()
    except Exception as exc:
        return "unverified", f"headless_launch_unavailable:{type(exc).__name__}"


def verify_web_project(
    html_path: Path,
    *,
    kind: str = "mini-game",
    prompt: str = "",
    run_headless: bool = True,
) -> dict[str, object]:
    """Run deterministic offline static contract checks and optional headless smoke check."""
    path = Path(html_path)
    if not path.is_file():
        return {
            "static_contract": "failed",
            "anti_quiz_framing": "failed",
            "browser_interaction": "unverified",
            "headless_reason": "file_missing",
            "violations": ["output_file_missing"],
        }

    text = path.read_text(encoding="utf-8")
    violations: list[str] = []
    if "<style>" not in text or "<script>" not in text:
        violations.append("missing_inline_style_or_script")
    if _EXTERNAL_URL_RE.search(text):
        violations.append("external_http_url_detected")
    if "prefers-reduced-motion" not in text:
        violations.append("missing_reduced_motion_support")
    if 'aria-live="polite"' not in text:
        violations.append("missing_aria_live_region")
    if kind == "mini-game" and "window.__CM__" not in text:
        violations.append("missing_rules_kernel_hook")

    framing = check_anti_quiz_framing(kind, prompt, text)
    if not framing["passed"]:
        violations.extend(str(v) for v in framing["violations"])  # type: ignore[arg-type]

    static_ok = not violations
    if run_headless and static_ok:
        browser_state, headless_reason = _try_playwright_smoke(path, kind=kind)
    elif not run_headless:
        browser_state, headless_reason = "unverified", "headless_skipped"
    else:
        browser_state, headless_reason = "unverified", "static_contract_failed"

    return {
        "static_contract": "verified" if static_ok else "failed",
        "anti_quiz_framing": "verified" if framing["passed"] else "failed",
        "browser_interaction": browser_state,
        "headless_reason": headless_reason,
        "violations": violations,
    }
