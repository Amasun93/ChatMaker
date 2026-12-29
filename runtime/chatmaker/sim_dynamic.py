"""Declarative dynamic board simulator & offline interactive preview generator for ChatSim V2.

Pure Python standard library implementation inspired by MIT-licensed alchaincyf/huashu-hardware
(df0bba8): turns any custom PCB + enclosure + interaction rule spec into:
  1. Headless automated requirement test results (`run_scene_tests`), and
  2. A zero-CDN, single-file offline interactive HTML preview (`render_dynamic_scene_html`).
"""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re
from typing import Any


INK_COLORS: dict[str, str] = {
    "黑": "#15181c",
    "black": "#15181c",
    "白": "#e6e5de",
    "white": "#e6e5de",
    "绿": "#145938",
    "green": "#145938",
    "蓝": "#133f82",
    "blue": "#133f82",
    "红": "#9d1f21",
    "red": "#9d1f21",
    "紫": "#3b1e63",
    "purple": "#3b1e63",
    "黄": "#c49612",
    "yellow": "#c49612",
}


def load_scene(scene_path: Path) -> dict[str, Any]:
    raw = Path(scene_path).expanduser().resolve().read_text(encoding="utf-8-sig")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("scene_must_be_object")
    return data


def _hex_to_rgb(value: str | None) -> list[int]:
    if not value:
        return [255, 176, 96]
    text = str(value).strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", text)
    if not m:
        return [255, 176, 96]
    h = m.group(1)
    return [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)]


def _normalize_color(val: Any, fallback: list[int] | None = None) -> list[int]:
    if isinstance(val, str):
        return _hex_to_rgb(val)
    if isinstance(val, (list, tuple)) and len(val) == 3:
        nums = [float(x) for x in val]
        if all(0.0 <= n <= 1.0 for n in nums) and any(0.0 < n < 1.0 for n in nums):
            return [int(round(n * 255)) for n in nums]
        return [max(0, min(255, int(round(n)))) for n in nums]
    return list(fallback or [255, 176, 96])


def _match_text(actual: str, expected: str) -> bool:
    if len(expected) >= 2 and expected.startswith("/") and expected.endswith("/"):
        return re.search(expected[1:-1], actual) is not None
    return actual == expected


class DynamicSceneSim:
    """Deterministic Python state-machine simulator matching the browser preview behavior."""

    def __init__(self, scene: dict[str, Any]) -> None:
        self.scene = scene
        self.now: float = 0.0
        self.skew: float = 0.0
        self.down: set[str] = set()
        self.values: dict[str, float] = {}
        self.turns: dict[str, int] = {}
        self.lights: dict[str, list[int]] = {}
        self.outputs: dict[str, int] = {}
        self.state: dict[str, Any] = dict(scene.get("initial_state") or {})
        self.log: list[dict[str, Any]] = []
        self._input_map: dict[str, dict[str, Any]] = {}
        self._light_meta: dict[str, dict[str, Any]] = {}

        for inp in scene.get("inputs") or []:
            ref = str(inp.get("ref") or "")
            if not ref:
                continue
            self._input_map[ref] = inp
            if inp.get("type") == "analog":
                self.values[ref] = float(inp.get("value", 0))
            if inp.get("type") == "encoder":
                self.turns[ref] = int(inp.get("value", 0))

        for light in scene.get("lights") or []:
            refs = light.get("refs") or ([light["ref"]] if light.get("ref") else [])
            for ref in refs:
                r = str(ref)
                self._light_meta[r] = light
                self.lights[r] = [0, 0, 0]

        for out in scene.get("outputs") or []:
            ref = str(out.get("ref") or out.get("name") or out.get("pin") or "")
            if ref:
                self.outputs[ref] = 0

        for ref in scene.get("hold") or []:
            if ref in self._input_map:
                self.down.add(str(ref))

        self._apply_rules("init", None, None)

    def _emit(self, kind: str, text: str) -> None:
        self.log.append({"t": round(self.now, 3), "kind": kind, "text": str(text)})

    def _apply_effect(self, effect: dict[str, Any]) -> None:
        if not isinstance(effect, dict):
            return
        if "light" in effect and isinstance(effect["light"], dict):
            for ref, col in effect["light"].items():
                r = str(ref)
                meta = self._light_meta.get(r, {})
                fallback = _hex_to_rgb(meta.get("color"))
                self.lights[r] = _normalize_color(col, fallback)
        if "lights_off" in effect:
            targets = effect["lights_off"]
            if targets == "*" or targets is True:
                for k in list(self.lights):
                    self.lights[k] = [0, 0, 0]
            elif isinstance(targets, list):
                for r in targets:
                    self.lights[str(r)] = [0, 0, 0]
        if "out" in effect and isinstance(effect["out"], dict):
            for k, v in effect["out"].items():
                iv = 1 if v else 0
                prev = self.outputs.get(str(k), 0)
                self.outputs[str(k)] = iv
                if iv != prev:
                    self._emit("out", f"{k}{'开' if iv else '关'}")
        if "set_state" in effect and isinstance(effect["set_state"], dict):
            for k, v in effect["set_state"].items():
                self.state[str(k)] = v
        if "inc_state" in effect and isinstance(effect["inc_state"], dict):
            for k, v in effect["inc_state"].items():
                cur = self.state.get(str(k), 0)
                self.state[str(k)] = cur + v
        if "log" in effect and effect["log"] is not None:
            self._emit("log", str(effect["log"]))

    def _matches(self, rule: dict[str, Any], event: str, ref: str | None, value: Any) -> bool:
        when = rule.get("when")
        if not isinstance(when, dict):
            return False
        if when.get("event") and str(when["event"]) != event:
            return False
        if when.get("ref") and str(when["ref"]) != str(ref or ""):
            return False
        if "state_eq" in when and isinstance(when["state_eq"], dict):
            for k, v in when["state_eq"].items():
                if self.state.get(k) != v:
                    return False
        if "value_gte" in when:
            if value is None or float(value) < float(when["value_gte"]):
                return False
        if "value_lt" in when:
            if value is None or float(value) >= float(when["value_lt"]):
                return False
        if "after_sec" in when:
            if (self.now + self.skew) < float(when["after_sec"]):
                return False
        if "turns_eq" in when:
            target_ref = str(when.get("ref") or ref or "")
            if self.turns.get(target_ref, 0) != int(when["turns_eq"]):
                return False
        return True

    def _apply_rules(self, event: str, ref: str | None, value: Any) -> None:
        for rule in self.scene.get("rules") or []:
            if not isinstance(rule, dict):
                continue
            if self._matches(rule, event, ref, value):
                self._apply_effect(rule.get("then") or {})

    def press(self, ref: str) -> None:
        if ref not in self._input_map:
            raise ValueError(f"unknown_input:{ref}")
        if ref in self.down:
            return
        self.down.add(ref)
        self._emit("do", f"按下{self._input_map[ref].get('name') or ref}")
        self._apply_rules("press", ref, 1)

    def release(self, ref: str) -> None:
        if ref not in self._input_map:
            raise ValueError(f"unknown_input:{ref}")
        if ref not in self.down:
            return
        self.down.discard(ref)
        self._emit("do", f"松开{self._input_map[ref].get('name') or ref}")
        self._apply_rules("release", ref, 0)

    def toggle(self, ref: str) -> None:
        if ref in self.down:
            self.release(ref)
        else:
            self.press(ref)

    def turn(self, ref: str, delta: int) -> None:
        if ref not in self._input_map:
            raise ValueError(f"unknown_input:{ref}")
        inp = self._input_map[ref]
        steps = int(inp.get("steps") or 1)
        raw_delta = int(delta) * steps
        # Optional encoder contact-bounce model (simplified deterministic jitter flag).
        effective = raw_delta // steps if steps > 1 else int(delta)
        self.turns[ref] = self.turns.get(ref, 0) + effective
        direction = "右" if delta >= 0 else "左"
        self._emit("do", f"{inp.get('name') or ref}{direction}转 {abs(int(delta))} 格")
        self._apply_rules("turn", ref, self.turns[ref])

    def set_value(self, ref: str, value: float) -> None:
        if ref not in self._input_map:
            raise ValueError(f"unknown_input:{ref}")
        self.values[ref] = float(value)
        self._emit("do", f"{self._input_map[ref].get('name') or ref} = {value}")
        self._apply_rules("set", ref, float(value))

    def skip(self, seconds: float) -> None:
        self.skew += float(seconds)
        self._emit("do", f"快进 {seconds} 秒")
        self._apply_rules("tick", None, self.now + self.skew)

    def advance_to(self, target_sec: float) -> None:
        if target_sec > self.now:
            self.now = float(target_sec)
            self._apply_rules("tick", None, self.now + self.skew)


def run_scene_tests(scene: dict[str, Any]) -> dict[str, Any]:
    """Execute declarative requirement tests inside a scene specification."""
    tests = scene.get("tests") or []
    results: list[dict[str, Any]] = []
    passed = 0
    for idx, case in enumerate(tests, 1):
        name = str(case.get("name") or f"test-{idx}")
        sim_scene = dict(scene)
        if "hold" in case:
            sim_scene["hold"] = list(case["hold"])
        sim = DynamicSceneSim(sim_scene)
        failures: list[str] = []
        try:
            steps = sorted(case.get("steps") or [], key=lambda item: float(item[0]))
            for step in steps:
                t = float(step[0])
                action = str(step[1])
                args = step[2:]
                sim.advance_to(t)
                if action == "press":
                    sim.press(str(args[0]))
                elif action == "release":
                    sim.release(str(args[0]))
                elif action == "toggle":
                    sim.toggle(str(args[0]))
                elif action == "turn":
                    sim.turn(str(args[0]), int(args[1]))
                elif action == "set":
                    sim.set_value(str(args[0]), float(args[1]))
                elif action == "skip":
                    sim.skip(float(args[0]))
                else:
                    raise ValueError(f"unsupported_step_action:{action}")
            until = case.get("until")
            if until is not None:
                sim.advance_to(float(until))
            elif steps:
                sim.advance_to(float(steps[-1][0]) + 0.5)
        except Exception as exc:
            failures.append(f"runtime_error:{type(exc).__name__}:{exc}")

        expect = case.get("expect") or {}
        for ref, want in (expect.get("lights") or {}).items():
            want_rgb = _normalize_color(want)
            got_rgb = sim.lights.get(str(ref), [0, 0, 0])
            if any(abs(got_rgb[i] - want_rgb[i]) > 10 for i in range(3)):
                failures.append(f"light {ref} expected {want_rgb}, got {got_rgb}")

        for key, want in (expect.get("out") or {}).items():
            got = sim.outputs.get(str(key), 0)
            want_i = 1 if want else 0
            if got != want_i:
                failures.append(f"out {key} expected {want_i}, got {got}")

        for key, want in (expect.get("state") or {}).items():
            got = sim.state.get(str(key))
            if got != want:
                failures.append(f"state {key} expected {want!r}, got {got!r}")

        if "log" in expect:
            got_logs = [e["text"] for e in sim.log if e["kind"] == "log"]
            want_logs = [str(x) for x in expect["log"]]
            if len(got_logs) != len(want_logs) or any(
                not _match_text(g, w) for g, w in zip(got_logs, want_logs)
            ):
                failures.append(f"log expected {want_logs}, got {got_logs}")

        ok = len(failures) == 0
        if ok:
            passed += 1
        results.append({"name": name, "passed": ok, "failures": failures})

    return {
        "success": passed == len(tests),
        "total": len(tests),
        "passed": passed,
        "failed": len(tests) - passed,
        "results": results,
    }


def _safe_inline_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")


def render_dynamic_scene_html(scene: dict[str, Any], *, test_report: dict[str, Any] | None = None) -> str:
    """Render a zero-CDN, single-file offline interactive HTML simulator for any custom board."""
    title = escape(str(scene.get("title") or "ChatSim 自定义板卡试玩台"))
    hint = escape(str(scene.get("hint") or "在下方点击按键、转动旋钮或调节滑块，提前验证电路与外壳体验。"))
    board = scene.get("board") or {}
    ink_key = str(board.get("ink") or scene.get("ink") or "黑").strip().lower()
    ink_hex = INK_COLORS.get(ink_key, ink_key if ink_key.startswith("#") else "#15181c")
    width_mm = float(board.get("width_mm") or 72)
    height_mm = float(board.get("height_mm") or 48)
    fast_mult = max(1, int(scene.get("fast") or 1))
    report = test_report if test_report is not None else run_scene_tests(scene)
    payload = {
        "scene": scene,
        "inkHex": ink_hex,
        "widthMm": width_mm,
        "heightMm": height_mm,
        "fastMult": fast_mult,
        "testReport": report,
    }
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{title} · ChatSim 离线试玩台</title>
<style>
  :root {{
    --bg: #f4f3ef; --card: #ffffff; --ink: #18181b; --muted: #64676e;
    --line: rgba(24,24,27,0.10); --accent: #0071e3; --ok: #15803d; --err: #b91c1c;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px; background: var(--bg); color: var(--ink);
    font: 14px/1.5 -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
  }}
  .wrap {{ max-width: 1080px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; flex-wrap: wrap; }}
  .title {{ margin: 0; font-size: 22px; font-weight: 700; letter-spacing: -0.02em; }}
  .sub {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
  .tools {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .btn {{
    appearance: none; border: 1px solid var(--line); background: var(--card); color: var(--ink);
    padding: 7px 13px; border-radius: 999px; cursor: pointer; font-size: 12.5px; font-weight: 600;
  }}
  .btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .grid {{ display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.85fr); gap: 16px; }}
  @media (max-width: 820px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--card); border: 1px solid var(--line); border-radius: 18px;
    padding: 18px; box-shadow: 0 6px 24px rgba(0,0,0,0.04);
  }}
  .stage {{
    min-height: 360px; display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle at 50% 35%, #ffffff, #eceae2); border-radius: 14px;
    perspective: 1100px; overflow: hidden; position: relative; padding: 20px;
  }}
  .board-wrap {{
    position: relative; transition: transform 0.55s cubic-bezier(.2,.8,.2,1);
    transform-style: preserve-3d;
  }}
  .board-wrap.flipped {{ transform: rotateY(180deg); }}
  .pcb {{
    position: relative; border-radius: 14px; background: {ink_hex};
    box-shadow: 0 24px 48px rgba(0,0,0,0.22), inset 0 0 0 2px rgba(212,175,55,0.45);
    padding: 18px; display: flex; flex-direction: column; justify-content: space-between;
    min-width: 280px; min-height: 190px; color: rgba(255,255,255,0.88);
    backface-visibility: hidden;
  }}
  .pcb-back {{
    position: absolute; inset: 0; border-radius: 14px; background: {ink_hex};
    transform: rotateY(180deg); backface-visibility: hidden; padding: 18px;
    box-shadow: 0 24px 48px rgba(0,0,0,0.22), inset 0 0 0 2px rgba(255,255,255,0.18);
    color: rgba(255,255,255,0.82); display: flex; flex-direction: column; justify-content: space-between;
  }}
  .enclosure-shell {{
    position: absolute; inset: -10px; border-radius: 20px; pointer-events: none;
    border: 3px solid rgba(233,228,216,0.92); background: rgba(233,228,216,0.24);
    box-shadow: 0 20px 50px rgba(0,0,0,0.16); transition: opacity 0.25s ease;
  }}
  .enclosure-shell.hidden {{ opacity: 0; }}
  .leds {{ display: flex; gap: 14px; flex-wrap: wrap; align-items: center; justify-content: center; margin: 12px 0; }}
  .led-dot {{
    width: 28px; height: 28px; border-radius: 50%; background: #2d3138;
    border: 2px solid rgba(255,255,255,0.28); transition: background 0.15s, box-shadow 0.15s;
    display: flex; align-items: center; justify-content: center; font-size: 9px; color: rgba(255,255,255,0.85);
  }}
  .controls {{ display: flex; flex-direction: column; gap: 10px; }}
  .ctrl-row {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 12px; border-radius: 12px; background: #f7f6f2; }}
  .ctrl-btn {{
    border: 0; border-radius: 10px; padding: 8px 14px; font-weight: 600; cursor: pointer;
    background: #18181b; color: #fff;
  }}
  .ctrl-btn:active {{ transform: scale(0.96); }}
  .ctrl-btn.on {{ background: #e8632c; }}
  .log {{ max-height: 170px; overflow: auto; font-family: ui-monospace, Consolas, monospace; font-size: 12px; background: #141619; color: #e2e8f0; border-radius: 12px; padding: 10px 12px; }}
  .badge {{ display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }}
  .badge.ok {{ background: #dcfce7; color: var(--ok); }}
  .badge.err {{ background: #fee2e2; color: var(--err); }}
  .test-item {{ display: flex; justify-content: space-between; gap: 8px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 12.5px; }}
  .test-item:last-child {{ border-bottom: 0; }}
  .meta-note {{ font-size: 11.5px; color: var(--muted); margin-top: 8px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <div>
      <h1 class="title">{title}</h1>
      <p class="sub">{hint}</p>
    </div>
    <div class="tools">
      <button type="button" class="btn" id="btnFlip">翻转看背面</button>
      <button type="button" class="btn active" id="btnCase">隐藏外壳</button>
      <button type="button" class="btn" id="btnFast">快进 {fast_mult}x</button>
      <button type="button" class="btn" id="btnReset">重置状态</button>
    </div>
  </div>
  <div class="grid">
    <div class="card">
      <div class="stage">
        <div class="board-wrap" id="boardWrap">
          <div class="enclosure-shell" id="enclosureShell"></div>
          <div class="pcb" id="pcbFront">
            <div style="display:flex;justify-content:space-between;font-size:11px;opacity:.75;">
              <span>{title}</span><span id="sizeTag">{width_mm:.0f} × {height_mm:.0f} mm</span>
            </div>
            <div class="leds" id="ledRack"></div>
            <div style="display:flex;justify-content:space-between;font-size:11px;opacity:.72;">
              <span id="clockTag">t = 0.0s</span><span id="outTag">输出：待机</span>
            </div>
          </div>
          <div class="pcb-back">
            <div style="font-size:11px;opacity:.8;">背面丝印预览（正字方向）</div>
            <div style="text-align:center;font-size:13px;letter-spacing:.08em;color:#d0a95a;">ChatSim 离线试产版</div>
            <div style="font-size:11px;opacity:.72;">请核对：背丝印正字 · 金属壳下方禁走正极线 · 真实亮度以打样实物为准</div>
          </div>
        </div>
      </div>
      <div class="meta-note">离线单文件仿真（零外链）：验证逻辑与交互时序；无线信号、温升、手感与真实亮度仍须实物上电验证。</div>
    </div>
    <div class="card" style="display:flex;flex-direction:column;gap:14px;">
      <div>
        <div style="font-weight:700;margin-bottom:8px;">交互控件</div>
        <div class="controls" id="ctrlPanel"></div>
      </div>
      <div>
        <div style="font-weight:700;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;">
          <span>自动化需求验收</span>
          <span class="badge {'ok' if report['success'] else 'err'}">{report['passed']}/{report['total']} 通过</span>
        </div>
        <div id="testList"></div>
      </div>
      <div>
        <div style="font-weight:700;margin-bottom:6px;">运行日志</div>
        <div class="log" id="logBox"></div>
      </div>
    </div>
  </div>
</div>
<script>
const DATA = {_safe_inline_json(payload)};
const scene = DATA.scene || {{}};
let state = Object.assign({{}}, scene.initial_state || {{}});
let lights = {{}};
let outs = {{}};
let turns = {{}};
let values = {{}};
let down = new Set();
let simTime = 0;
let fastOn = false;

function hexToRgb(h) {{
  const m = /^#([0-9a-fA-F]{{6}})$/.exec(String(h || '#ffb060'));
  if (!m) return [255, 176, 96];
  const s = m[1];
  return [parseInt(s.slice(0,2),16), parseInt(s.slice(2,4),16), parseInt(s.slice(4,6),16)];
}}
function normRgb(v, fb) {{
  if (typeof v === 'string') return hexToRgb(v);
  if (Array.isArray(v) && v.length === 3) {{
    if (v.every(n => n >= 0 && n <= 1) && v.some(n => n > 0 && n < 1)) return v.map(n => Math.round(n * 255));
    return v.map(n => Math.max(0, Math.min(255, Math.round(n))));
  }}
  return fb || [255,176,96];
}}
function addLog(msg) {{
  const box = document.getElementById('logBox');
  const line = document.createElement('div');
  line.textContent = '[' + simTime.toFixed(1) + 's] ' + msg;
  box.appendChild(line);
  box.scrollTop = box.scrollHeight;
}}
function beep(freq) {{
  try {{
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    const ctx = new AC();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = freq || 2400;
    gain.gain.value = 0.04;
    osc.connect(gain); gain.connect(ctx.destination);
    osc.start(); osc.stop(ctx.currentTime + 0.09);
  }} catch (_) {{}}
}}
function applyEffect(eff) {{
  if (!eff) return;
  if (eff.light) {{
    Object.entries(eff.light).forEach(([r, c]) => {{ lights[r] = normRgb(c); }});
  }}
  if (eff.lights_off) {{
    const arr = eff.lights_off === '*' || eff.lights_off === true ? Object.keys(lights) : eff.lights_off;
    arr.forEach(r => {{ lights[r] = [0,0,0]; }});
  }}
  if (eff.out) {{
    Object.entries(eff.out).forEach(([k, v]) => {{
      const iv = v ? 1 : 0;
      if (outs[k] !== iv) {{ outs[k] = iv; addLog(k + (iv ? ' 开' : ' 关')); if (iv) beep(2400); }}
    }});
  }}
  if (eff.set_state) Object.assign(state, eff.set_state);
  if (eff.inc_state) Object.entries(eff.inc_state).forEach(([k, d]) => {{ state[k] = (state[k] || 0) + d; }});
  if (eff.log !== undefined) addLog(String(eff.log));
}}
function applyRules(ev, ref, val) {{
  (scene.rules || []).forEach(rule => {{
    const w = rule.when || {{}};
    if (w.event && w.event !== ev) return;
    if (w.ref && w.ref !== ref) return;
    if (w.state_eq && Object.entries(w.state_eq).some(([k, v]) => state[k] !== v)) return;
    if (w.value_gte !== undefined && (val === null || Number(val) < Number(w.value_gte))) return;
    if (w.value_lt !== undefined && (val === null || Number(val) >= Number(w.value_lt))) return;
    if (w.after_sec !== undefined && simTime < Number(w.after_sec)) return;
    if (w.turns_eq !== undefined && (turns[w.ref || ref] || 0) !== Number(w.turns_eq)) return;
    applyEffect(rule.then || {{}});
  }});
  renderBoard();
}}
function renderBoard() {{
  const rack = document.getElementById('ledRack');
  rack.innerHTML = '';
  Object.keys(lights).forEach(ref => {{
    const [r,g,b] = lights[ref] || [0,0,0];
    const on = (r + g + b) > 10;
    const el = document.createElement('div');
    el.className = 'led-dot';
    el.textContent = ref;
    if (on) {{
      el.style.background = `rgb(${{r}},${{g}},${{b}})`;
      el.style.boxShadow = `0 0 18px rgba(${{r}},${{g}},${{b}},0.85)`;
      el.style.color = (r*0.299 + g*0.587 + b*0.114) > 150 ? '#111' : '#fff';
    }}
    rack.appendChild(el);
  }});
  document.getElementById('clockTag').textContent = 't = ' + simTime.toFixed(1) + 's';
  const activeOuts = Object.entries(outs).filter(([,v]) => v).map(([k]) => k);
  document.getElementById('outTag').textContent = activeOuts.length ? ('输出：' + activeOuts.join(', ')) : '输出：待机';
}}
function resetAll() {{
  state = Object.assign({{}}, scene.initial_state || {{}});
  lights = {{}}; outs = {{}}; turns = {{}}; values = {{}}; down.clear(); simTime = 0;
  (scene.lights || []).forEach(l => {{
    (l.refs || (l.ref ? [l.ref] : [])).forEach(r => {{ lights[r] = [0,0,0]; }});
  }});
  (scene.outputs || []).forEach(o => {{ outs[o.ref || o.name || o.pin] = 0; }});
  (scene.inputs || []).forEach(i => {{
    if (i.type === 'analog') values[i.ref] = Number(i.value || 0);
    if (i.type === 'encoder') turns[i.ref] = Number(i.value || 0);
  }});
  document.getElementById('logBox').innerHTML = '';
  addLog('仿真已重置');
  applyRules('init', null, null);
}}
function buildControls() {{
  const panel = document.getElementById('ctrlPanel');
  panel.innerHTML = '';
  (scene.inputs || []).forEach(i => {{
    const row = document.createElement('div');
    row.className = 'ctrl-row';
    const label = document.createElement('span');
    label.textContent = (i.name || i.ref) + ' (' + i.ref + ')';
    row.appendChild(label);
    if (i.type === 'button' || i.type === 'touch') {{
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'ctrl-btn'; b.textContent = '按住 / 点击';
      const dn = () => {{ if (down.has(i.ref)) return; down.add(i.ref); b.classList.add('on'); addLog('按下 ' + (i.name || i.ref)); applyRules('press', i.ref, 1); }};
      const up = () => {{ if (!down.has(i.ref)) return; down.delete(i.ref); b.classList.remove('on'); addLog('松开 ' + (i.name || i.ref)); applyRules('release', i.ref, 0); }};
      b.addEventListener('pointerdown', dn);
      b.addEventListener('pointerup', up);
      b.addEventListener('pointerleave', up);
      row.appendChild(b);
    }} else if (i.type === 'toggle') {{
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'ctrl-btn'; b.textContent = '切换';
      b.addEventListener('click', () => {{
        if (down.has(i.ref)) {{ down.delete(i.ref); b.classList.remove('on'); applyRules('release', i.ref, 0); }}
        else {{ down.add(i.ref); b.classList.add('on'); applyRules('press', i.ref, 1); }}
      }});
      row.appendChild(b);
    }} else if (i.type === 'encoder') {{
      const box = document.createElement('div');
      box.style.display = 'flex'; box.style.gap = '6px';
      const l = document.createElement('button'); l.className = 'ctrl-btn'; l.textContent = '↺ -1';
      const r = document.createElement('button'); r.className = 'ctrl-btn'; r.textContent = '↻ +1';
      l.onclick = () => {{ turns[i.ref] = (turns[i.ref] || 0) - 1; applyRules('turn', i.ref, turns[i.ref]); }};
      r.onclick = () => {{ turns[i.ref] = (turns[i.ref] || 0) + 1; applyRules('turn', i.ref, turns[i.ref]); }};
      box.append(l, r); row.appendChild(box);
    }} else if (i.type === 'analog') {{
      const s = document.createElement('input');
      s.type = 'range'; s.min = i.min ?? 0; s.max = i.max ?? 100; s.value = i.value ?? 50;
      s.oninput = () => {{ values[i.ref] = Number(s.value); applyRules('set', i.ref, values[i.ref]); }};
      row.appendChild(s);
    }}
    panel.appendChild(row);
  }});
}}
function renderTests() {{
  const box = document.getElementById('testList');
  const results = (DATA.testReport && DATA.testReport.results) || [];
  if (!results.length) {{ box.innerHTML = '<div style="font-size:12px;color:#64676e;">未声明自动化测试用例</div>'; return; }}
  box.innerHTML = results.map(r => `<div class="test-item"><span>${{r.name}}</span><span class="badge ${{r.passed ? 'ok' : 'err'}}">${{r.passed ? '通过' : '不符'}}</span></div>`).join('');
}}
document.getElementById('btnFlip').onclick = (e) => {{
  const w = document.getElementById('boardWrap');
  w.classList.toggle('flipped');
  e.target.classList.toggle('active');
}};
document.getElementById('btnCase').onclick = (e) => {{
  const sh = document.getElementById('enclosureShell');
  const hidden = sh.classList.toggle('hidden');
  e.target.textContent = hidden ? '显示外壳' : '隐藏外壳';
  e.target.classList.toggle('active', !hidden);
}};
document.getElementById('btnFast').onclick = (e) => {{
  fastOn = !fastOn;
  e.target.classList.toggle('active', fastOn);
}};
document.getElementById('btnReset').onclick = resetAll;
setInterval(() => {{
  simTime += fastOn ? 0.2 * DATA.fastMult : 0.2;
  applyRules('tick', null, simTime);
}}, 200);
buildControls();
renderTests();
resetAll();
</script>
</body>
</html>
"""
