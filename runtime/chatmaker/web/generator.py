from __future__ import annotations

import argparse
import html
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from ..cli_json import load_json_object
from .craft_kit import dna_for_direction, render_craft_bundle
from .directions import DesignDirection, suggest_directions
from .game_templates import render_game
from .premium_templates import render_mission_console, render_spatial_glass
from .verifier import verify_web_project


@dataclass(frozen=True)
class WebProjectRequest:
    kind: str
    title: str
    prompt: str
    primary_label: str
    direction_id: str = "auto"


@dataclass(frozen=True)
class GeneratedWebProject:
    path: Path
    direction_id: str
    evidence: dict[str, str]


def _direction_for(request: WebProjectRequest) -> DesignDirection:
    if not request.direction_id or request.direction_id == "auto":
        return suggest_directions(request.kind, limit=1)[0]
    for direction in suggest_directions(request.kind):
        if direction.id == request.direction_id:
            return direction
    raise ValueError(
        f"direction {request.direction_id!r} is not available for kind {request.kind!r}"
    )


def _render(request: WebProjectRequest, direction: DesignDirection) -> str:
    if request.kind == "mini-game":
        return render_game(
            title=request.title,
            prompt=request.prompt,
            start_label=request.primary_label,
            direction=direction,
        )

    if request.kind == "classroom-tool" and direction.id == "editorial-signal":
        return render_spatial_glass(
            title=request.title,
            prompt=request.prompt,
            label=request.primary_label,
            direction=direction,
        )

    if request.kind == "hardware-interface" and direction.id == "device-console":
        return render_mission_console(
            title=request.title,
            prompt=request.prompt,
            label=request.primary_label,
            direction=direction,
        )

    title = html.escape(request.title, quote=True)
    prompt = html.escape(request.prompt, quote=True)
    label = html.escape(request.primary_label, quote=True)
    is_hardware = request.kind == "hardware-interface"
    mode_note = (
        "本页只演示浏览器交互，不代表任何硬件已经连接。"
        if is_hardware
        else "每次轻触都会留下一个清楚、可撤销的课堂信号。"
    )
    initial_state = "disconnected" if is_hardware else "ready"
    mode = "simulation" if is_hardware else "classroom"
    caption = "模拟设备连接状态" if is_hardware else "条课堂信号已经收到"
    initial_status = "模拟设备未连接" if is_hardware else "页面已准备好"
    interaction_script = (
        """const connected=card.dataset.state==='connected';
      card.dataset.state=connected?'disconnected':'connected';
      count.value=connected?'0':'1';
      status.textContent=connected?'模拟设备未连接':'模拟设备已连接（仅浏览器演示）';
      primary.textContent=connected?'连接模拟设备':'断开模拟设备';"""
        if is_hardware
        else """count.value=String(Number(count.value)+1); card.dataset.state='active';
      status.textContent=`已收到第 ${count.value} 条信号`;
      window.setTimeout(()=>{card.dataset.state='ready';},360);"""
    )
    paper, ink, accent, glow = direction.palette
    dna = dna_for_direction(direction.id)
    craft_css, _ = render_craft_bundle(dna=dna.id)
    return f'''<!doctype html>
<html lang="zh-CN" data-dna="{dna.id}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
{craft_css}
    :root {{ --paper:{paper}; --ink:{ink}; --accent:{accent}; --glow:{glow}; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; min-height:100vh; color:var(--dna-ink, var(--ink)); background:
      radial-gradient(circle at 14% 8%, color-mix(in srgb,var(--glow) 34%,transparent), transparent 28rem),
      var(--dna-bg, var(--paper));
      font-family:"Avenir Next","PingFang SC",system-ui,sans-serif; }}
    main {{ width:min(1080px,100%); min-height:100vh; margin:auto; padding:clamp(22px,5vw,72px); display:grid;
      grid-template-columns:minmax(0,1.25fr) minmax(250px,.75fr); gap:clamp(28px,6vw,88px); align-items:center; }}
    .eyebrow {{ display:inline-flex; align-items:center; gap:10px; font-size:.78rem; font-weight:700; letter-spacing:.16em; text-transform:uppercase; }}
    .eyebrow::before {{ content:""; width:34px; height:4px; background:var(--dna-accent, var(--accent)); transform:rotate(-4deg); }}
    h1 {{ max-width:9ch; margin:.35em 0 .28em; font-family:"Iowan Old Style","Palatino Linotype",Georgia,serif;
      font-size:clamp(3.4rem,10vw,8.8rem); line-height:.82; letter-spacing:-.065em; text-wrap:balance; }}
    .prompt {{ max-width:34rem; font-size:clamp(1.15rem,2.2vw,1.65rem); line-height:1.45; }}
    .card {{ position:relative; padding:clamp(24px,4vw,44px); border:1px solid var(--dna-border, var(--ink)); border-radius:var(--dna-radius, 20px);
      background:var(--dna-surface, color-mix(in srgb,var(--paper) 82%,white)); box-shadow:var(--dna-shadow, 0 16px 32px rgba(0,0,0,.14)); }}
    .count {{ display:block; font-family:"Iowan Old Style",Georgia,serif; font-size:clamp(5rem,15vw,9rem); line-height:.82; color:var(--dna-accent, var(--accent)); font-variant-numeric:tabular-nums; }}
    .caption {{ margin:12px 0 24px; font-weight:700; }}
    button {{ width:100%; min-height:56px; padding:14px 18px; border:1px solid var(--dna-accent, var(--ink)); border-radius:999px; color:var(--dna-accent-ink, var(--paper));
      background:var(--dna-accent, var(--ink)); font:inherit; font-weight:700; cursor:pointer; box-shadow:0 7px 0 color-mix(in srgb,var(--dna-accent, var(--accent)) 65%, black); transition:transform .16s var(--craft-ease-out),box-shadow .16s var(--craft-ease-out); }}
    @media (hover: hover) and (pointer: fine) {{ button:hover {{ transform:translateY(-2px); box-shadow:0 9px 0 color-mix(in srgb,var(--dna-accent, var(--accent)) 65%, black); }} }}
    button:active {{ transform:scale(.97); box-shadow:0 2px 0 color-mix(in srgb,var(--dna-accent, var(--accent)) 65%, black); }}
    button:focus-visible {{ outline:4px solid var(--glow); outline-offset:5px; }}
    .status {{ min-height:1.5em; margin:22px 0 0; font-weight:700; }}
    .note {{ grid-column:1/-1; margin:0; padding-top:20px; border-top:1px solid var(--dna-border, color-mix(in srgb,var(--ink) 28%,transparent)); font-size:.86rem; }}
    [data-state="active"] .count {{ animation:stamp .34s var(--craft-ease-out); }}
    @keyframes stamp {{ 45% {{ transform:scale(1.08); }} }}
    @media (max-width:720px) {{ main {{ grid-template-columns:1fr; align-content:center; }} h1 {{ font-size:clamp(3.7rem,20vw,6.3rem); }} }}
    @media (prefers-reduced-motion:reduce) {{ *,*::before,*::after {{ animation:none!important; transition:none!important; }} }}
  </style>
</head>
<body>
  <main data-dna="{dna.id}">
    <section>
      <span class="eyebrow">ChatWeb · {html.escape(direction.name)}</span>
      <h1>{title}</h1>
      <p class="prompt">{prompt}</p>
    </section>
    <section class="card" data-state="{initial_state}" data-mode="{mode}" aria-label="互动区">
      <output class="count" id="count">0</output>
      <p class="caption">{caption}</p>
      <button id="primary" type="button">{label}</button>
      <p class="status" id="status" aria-live="polite">{initial_status}</p>
    </section>
    <p class="note">{html.escape(mode_note)}</p>
  </main>
  <script>
    const card=document.querySelector('.card');
    const count=document.querySelector('#count');
    const status=document.querySelector('#status');
    const primary=document.querySelector('#primary');
    document.querySelector('#primary').addEventListener('click',()=>{{
      {interaction_script}
    }});
  </script>
</body>
</html>
'''


def generate_single_file(
    request: WebProjectRequest,
    output: Path,
    *,
    verify: bool = False,
    run_headless: bool = True,
) -> GeneratedWebProject:
    direction = _direction_for(request)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(_render(request, direction), encoding="utf-8")
    evidence: dict[str, str] = {
        "generated": "verified",
        "browser_interaction": "unverified",
        "hardware_connectivity": (
            "unverified" if request.kind == "hardware-interface" else "not_applicable"
        ),
    }
    if verify:
        report = verify_web_project(
            output,
            kind=request.kind,
            prompt=request.prompt,
            run_headless=run_headless,
        )
        evidence.update(
            {
                "static_contract": str(report["static_contract"]),
                "anti_quiz_framing": str(report["anti_quiz_framing"]),
                "browser_interaction": str(report["browser_interaction"]),
                "headless_reason": str(report["headless_reason"]),
            }
        )
    return GeneratedWebProject(
        path=output,
        direction_id=direction.id,
        evidence=evidence,
    )


def _request_from_args(request_json: str | None, request_file: str | None) -> WebProjectRequest:
    payload: dict[str, Any] = load_json_object(
        inline_json=request_json,
        file_path=request_file,
        arg_name="--request-json",
    )
    return WebProjectRequest(**payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate one self-contained ChatWeb HTML file.")
    parser.add_argument("--request-json", default=None, help="JSON request object or '-' for stdin.")
    parser.add_argument("--request-file", default=None, help="UTF-8 JSON file path (safe on Windows PowerShell).")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    result = generate_single_file(_request_from_args(args.request_json, args.request_file), args.output)
    print(json.dumps({**asdict(result), "path": str(result.path)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
