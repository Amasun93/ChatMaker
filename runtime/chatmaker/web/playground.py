from __future__ import annotations

import argparse
import html
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from ..cli_json import load_json_object
from .directions import DesignDirection, suggest_directions, validate_advanced_flag


@dataclass(frozen=True)
class PlaygroundRequest:
    kind: str
    title: str
    brief: str
    advanced: bool = False


@dataclass(frozen=True)
class GeneratedPlayground:
    path: Path
    direction_ids: tuple[str, ...]
    evidence: dict[str, str]


def _direction_card(direction: DesignDirection, index: int) -> str:
    paper, ink, accent, glow = direction.palette
    level = "进阶方向" if direction.advanced else "基础方向"
    return f'''
      <article class="direction-card" data-aesthetic="{html.escape(direction.aesthetic)}"
        style="--card-paper:{paper};--card-ink:{ink};--card-accent:{accent};--card-glow:{glow}">
        <div class="specimen" aria-hidden="true">
          <span class="index">0{index}</span>
          <span class="signal"></span>
          <span class="specimen-name">{html.escape(direction.name)}</span>
        </div>
        <div class="direction-copy">
          <p class="level">{level}</p>
          <h2>{html.escape(direction.name)}</h2>
          <p class="feeling">{html.escape(direction.feeling)}</p>
          <dl>
            <div><dt>主要互动</dt><dd>{html.escape(direction.primary_interaction)}</dd></div>
            <div><dt>适合场景</dt><dd>{html.escape(direction.best_for)}</dd></div>
            <div><dt>取舍</dt><dd>{html.escape(direction.tradeoff)}</dd></div>
          </dl>
          <button class="choose-direction" type="button" data-direction-id="{html.escape(direction.id)}"
            aria-pressed="false">选择这个方向</button>
        </div>
      </article>'''


def _render(request: PlaygroundRequest, directions: list[DesignDirection]) -> str:
    title = html.escape(request.title, quote=True)
    brief = html.escape(request.brief, quote=True)
    hardware_note = (
        '    <aside class="simulation-note" data-state="disconnected" role="note"><strong>模拟比较（未连接硬件）</strong>'
        "这里只比较界面与浏览器操作，当前处于未连接（disconnected）模拟比较态，不代表任何硬件已经连接。</aside>\n"
        if request.kind == "hardware-interface"
        else ""
    )
    cards = "".join(
        _direction_card(direction, index)
        for index, direction in enumerate(directions, start=1)
    )
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    :root {{ --paper:#eee9dc; --ink:#171a17; --accent:#d84b32; --line:#bbb4a4; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; min-width:0; color:var(--ink); background:
      linear-gradient(90deg,transparent 0 49.7%,rgba(23,26,23,.045) 49.8% 50.2%,transparent 50.3%),
      repeating-linear-gradient(0deg,transparent 0 31px,rgba(23,26,23,.035) 32px),var(--paper);
      font-family:"Avenir Next","Trebuchet MS",sans-serif; }}
    main {{ width:min(1180px,100%); margin:auto; padding:clamp(22px,5vw,72px); }}
    header {{ display:grid; grid-template-columns:minmax(0,1.15fr) minmax(220px,.55fr); gap:32px;
      align-items:end; padding:12px 0 clamp(38px,7vw,88px); border-top:8px solid var(--ink); }}
    .kicker,.level {{ margin:0 0 10px; font-size:.72rem; font-weight:900; letter-spacing:.16em; text-transform:uppercase; }}
    .kicker {{ color:var(--accent); }}
    h1 {{ max-width:12ch; margin:0; font-family:"Bodoni 72","Bodoni MT",Didot,serif;
      font-size:clamp(3.3rem,9vw,7.8rem); line-height:.82; letter-spacing:-.055em; }}
    .brief {{ margin:0; padding:20px 0 0; border-top:1px solid var(--line); font-size:clamp(1rem,2vw,1.3rem); line-height:1.55; }}
    .simulation-note {{ margin:-34px 0 34px; padding:14px 18px; border:2px solid #8a4c1f;
      color:#4f2c15; background:#f5dcae; line-height:1.5; }}
    .simulation-note strong {{ margin-right:10px; text-transform:uppercase; letter-spacing:.1em; }}
    .directions {{ display:grid; gap:clamp(22px,4vw,46px); }}
    .direction-card {{ display:grid; grid-template-columns:minmax(230px,.8fr) minmax(0,1.2fr); min-width:0;
      overflow:hidden; border:2px solid var(--card-ink); color:var(--card-ink); background:var(--card-paper);
      box-shadow:10px 12px 0 color-mix(in srgb,var(--card-ink) 80%,transparent); }}
    .specimen {{ position:relative; min-height:330px; overflow:hidden; padding:24px; background:var(--card-ink); color:var(--card-paper); }}
    .index {{ position:absolute; top:18px; left:20px; z-index:2; font-weight:900; letter-spacing:.16em; }}
    .signal {{ position:absolute; inset:28% 13% 18%; background:var(--card-accent); }}
    .specimen-name {{ position:absolute; right:20px; bottom:18px; left:20px; z-index:2;
      font-size:clamp(2rem,5vw,4.7rem); font-weight:900; line-height:.86; letter-spacing:-.04em; }}
    .direction-copy {{ min-width:0; padding:clamp(24px,4vw,48px); }}
    .level {{ color:var(--card-accent); }}
    h2 {{ margin:0 0 12px; font-family:"Iowan Old Style","Palatino Linotype",Georgia,serif;
      font-size:clamp(2rem,4.4vw,4.1rem); line-height:.95; }}
    .feeling {{ max-width:39rem; margin:0 0 24px; font-size:clamp(1.05rem,2vw,1.35rem); line-height:1.5; }}
    dl {{ display:grid; gap:0; margin:0 0 26px; border-top:1px solid color-mix(in srgb,var(--card-ink) 30%,transparent); }}
    dl div {{ display:grid; grid-template-columns:6.2rem 1fr; gap:14px; padding:13px 0;
      border-bottom:1px solid color-mix(in srgb,var(--card-ink) 20%,transparent); }}
    dt {{ font-weight:900; }} dd {{ margin:0; line-height:1.45; }}
    button {{ min-height:48px; padding:11px 19px; border:2px solid var(--card-ink); color:var(--card-paper);
      background:var(--card-ink); font:900 1rem/1 "Avenir Next","Trebuchet MS",sans-serif; cursor:pointer;
      transition:transform .18s ease,box-shadow .18s ease; }}
    button:hover {{ transform:translateY(-3px); box-shadow:0 6px 0 var(--card-accent); }}
    button[aria-pressed="true"] {{ color:var(--card-ink); background:var(--card-glow); box-shadow:0 6px 0 var(--card-accent); }}
    button:focus-visible {{ outline:4px solid var(--card-accent); outline-offset:4px; }}
    .selection {{ position:sticky; bottom:12px; z-index:5; min-height:48px; margin:34px auto 0; padding:13px 18px;
      border:2px solid var(--ink); color:var(--paper); background:var(--ink); box-shadow:7px 7px 0 var(--accent);
      font-weight:850; text-align:center; }}

    [data-aesthetic="editorial-signal"] .signal {{ transform:rotate(-8deg); clip-path:polygon(0 8%,100% 0,88% 100%,7% 87%); }}
    [data-aesthetic="editorial-signal"] .specimen::after {{ content:""; position:absolute; inset:16% 18%; border:3px solid var(--card-glow); transform:rotate(6deg); }}
    [data-aesthetic="tactile-spark"] {{ border-radius:34px 8px 34px 8px; }}
    [data-aesthetic="tactile-spark"] .specimen {{ background:var(--card-glow); color:var(--card-ink); }}
    [data-aesthetic="tactile-spark"] .signal {{ inset:24% 16%; border:8px solid var(--card-ink); border-radius:50%; box-shadow:12px 14px 0 var(--card-accent); }}
    [data-aesthetic="quiet-focus"] {{ box-shadow:0 18px 50px rgba(23,34,29,.13); }}
    [data-aesthetic="quiet-focus"] .specimen {{ background:var(--card-paper); color:var(--card-ink); }}
    [data-aesthetic="quiet-focus"] .signal {{ inset:30% 27%; border-radius:50%; opacity:.72; }}
    [data-aesthetic="field-notebook"] {{ transform:rotate(-.35deg); border-style:dashed; }}
    [data-aesthetic="field-notebook"] .specimen {{ color:var(--card-ink); background:
      radial-gradient(circle,var(--card-glow) 1.5px,transparent 1.7px) 0 0/18px 18px,var(--card-paper); }}
    [data-aesthetic="field-notebook"] .signal {{ inset:22% 12% 24%; border-radius:52% 34% 48% 25%; transform:rotate(9deg); opacity:.88; }}
    [data-aesthetic="field-notebook"] .specimen-name {{ font-family:"American Typewriter","Courier New",monospace; transform:rotate(-3deg); }}
    [data-aesthetic="stage-cue"] {{ border-color:var(--card-glow); box-shadow:10px 12px 0 var(--card-accent); }}
    [data-aesthetic="stage-cue"] .specimen {{ background:var(--card-ink); }}
    [data-aesthetic="stage-cue"] .signal {{ inset:0 29%; transform:skew(-14deg); background:linear-gradient(var(--card-glow),var(--card-accent)); }}
    [data-aesthetic="stage-cue"] .specimen-name {{ font-family:"Bodoni 72","Bodoni MT",Didot,serif; text-transform:uppercase; }}
    [data-aesthetic="device-console"] .specimen {{ background:repeating-linear-gradient(90deg,#101714 0 2px,#17221d 2px 34px); }}
    [data-aesthetic="device-console"] .signal {{ inset:27% 12%; border:2px solid var(--card-glow); background:transparent; box-shadow:inset 0 0 0 18px var(--card-accent); }}
    [data-aesthetic="tactile-control"] {{ border-radius:46px; }}
    [data-aesthetic="tactile-control"] .signal {{ inset:23% 18%; border:9px solid var(--card-paper); border-radius:999px; box-shadow:0 15px 0 #090b0e; }}
    [data-aesthetic="field-monitor"] .signal {{ clip-path:polygon(0 72%,18% 55%,34% 66%,51% 19%,68% 42%,84% 30%,100% 8%,100% 100%,0 100%); }}
    [data-aesthetic="flight-deck"] .specimen {{ background:repeating-linear-gradient(0deg,#111817 0 28px,#27302c 29px); }}
    [data-aesthetic="flight-deck"] .signal {{ inset:25% 11%; border:3px solid var(--card-accent); background:transparent; clip-path:polygon(0 0,88% 0,100% 22%,100% 100%,12% 100%,0 78%); }}
    [data-aesthetic="flight-deck"] .signal::after {{ content:"ARM"; position:absolute; right:12px; bottom:10px; color:var(--card-accent); font-weight:900; letter-spacing:.2em; }}
    [data-aesthetic="botanical-lab"] {{ border-radius:70px 8px 70px 8px; }}
    [data-aesthetic="botanical-lab"] .specimen {{ color:var(--card-ink); background:var(--card-paper); }}
    [data-aesthetic="botanical-lab"] .signal {{ inset:18% 17%; border:16px double var(--card-glow); border-radius:48% 52% 42% 58%; background:var(--card-accent); transform:rotate(-12deg); }}
    [data-aesthetic="botanical-lab"] .specimen-name {{ font-family:"Hoefler Text","Palatino Linotype",Georgia,serif; font-style:italic; }}

    .craft-lab {{
      --lab-bg:#ffffff; --lab-surface:#f5f5f7; --lab-ink:#1d1d1f; --lab-accent:#0066cc;
      --lab-border:rgba(29,29,31,.14); --lab-radius:20px; --lab-shadow:0 18px 42px rgba(29,29,31,.12);
      margin:44px 0 12px; padding:clamp(20px,4vw,36px); border:2px solid var(--ink);
      background:var(--lab-bg); color:var(--lab-ink); box-shadow:10px 12px 0 color-mix(in srgb,var(--ink) 80%,transparent);
      transition:background-color .22s cubic-bezier(.23,1,.32,1),color .22s cubic-bezier(.23,1,.32,1);
    }}
    .craft-head {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-end; gap:16px; margin-bottom:20px; }}
    .craft-kicker {{ margin:0 0 6px; font-size:.75rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; color:var(--lab-accent); }}
    .craft-head h2 {{ margin:0; font-family:"PingFang SC","Microsoft YaHei",sans-serif; font-size:clamp(1.4rem,3vw,2.1rem); font-weight:700; letter-spacing:-.025em; }}
    .craft-sub {{ margin:6px 0 0; font-size:.95rem; opacity:.82; max-width:56ch; }}
    .dna-pills {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:20px; }}
    .dna-pill {{
      min-height:44px; padding:8px 14px; border-radius:999px; border:1px solid var(--lab-border);
      background:var(--lab-surface); color:var(--lab-ink); font:600 .88rem/1.2 inherit; cursor:pointer;
      transition:transform .14s cubic-bezier(.23,1,.32,1),background-color .18s,color .18s;
    }}
    .dna-pill[aria-pressed="true"] {{ background:var(--lab-accent); color:#fff; border-color:var(--lab-accent); }}
    .dna-pill[data-dna="raycast"][aria-pressed="true"] {{ color:#090a0d; }}
    .dna-pill:active,.seg-btn:active,.hold-btn:active,.flip-card:active {{ transform:scale(.97); }}
    .craft-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:16px; }}
    .craft-cell {{
      min-width:0; padding:18px; border:1px solid var(--lab-border); border-radius:var(--lab-radius);
      background:var(--lab-surface); box-shadow:var(--lab-shadow); display:flex; flex-direction:column; gap:12px; justify-content:space-between;
    }}
    .craft-cell h3 {{ margin:0; font-size:1rem; font-weight:600; }}
    .craft-cell p {{ margin:0; font-size:.86rem; opacity:.8; }}
    .craft-num {{ font-variant-numeric:tabular-nums; font-weight:700; font-size:.9rem; color:var(--lab-accent); }}
    .squish-switch {{
      display:inline-flex; align-items:center; gap:12px; min-height:44px; padding:6px 12px 6px 6px;
      border-radius:999px; border:1px solid var(--lab-border); background:var(--lab-bg); color:var(--lab-ink);
      cursor:pointer; font-weight:600; width:fit-content;
      transition:transform .14s cubic-bezier(.23,1,.32,1);
    }}
    .squish-track {{ position:relative; width:52px; height:30px; border-radius:999px; background:rgba(128,128,140,.28); transition:background-color .2s; }}
    .squish-knob {{
      position:absolute; top:3px; left:3px; width:24px; height:24px; border-radius:50%; background:#fff;
      box-shadow:0 2px 6px rgba(0,0,0,.22);
      transition:transform .28s cubic-bezier(.34,1.56,.64,1);
    }}
    .squish-switch[aria-checked="true"] .squish-track {{ background:var(--lab-accent); }}
    .squish-switch[aria-checked="true"] .squish-knob {{ transform:translateX(22px); }}
    .squish-switch:active .squish-knob {{ transform:scaleX(1.16) scaleY(.9); }}
    .squish-switch[aria-checked="true"]:active .squish-knob {{ transform:translateX(20px) scaleX(1.16) scaleY(.9); }}
    .seg-bar {{
      position:relative; display:grid; grid-template-columns:repeat(3,1fr); padding:4px; border-radius:12px;
      background:rgba(128,128,140,.16); border:1px solid var(--lab-border);
    }}
    .seg-thumb {{
      position:absolute; top:4px; bottom:4px; left:4px; width:calc((100% - 8px)/3); border-radius:9px;
      background:var(--lab-accent); transition:transform .26s cubic-bezier(.34,1.4,.64,1);
    }}
    .seg-btn {{
      position:relative; z-index:1; min-height:44px; border:none; background:transparent; color:var(--lab-ink);
      font:600 .88rem/1 inherit; cursor:pointer; padding:0 6px; box-shadow:none;
      transition:color .18s,transform .14s cubic-bezier(.23,1,.32,1);
    }}
    .seg-btn[aria-selected="true"] {{ color:#fff; }}
    .craft-lab[data-active-dna="raycast"] .seg-btn[aria-selected="true"] {{ color:#090a0d; }}
    .hold-btn {{
      position:relative; overflow:hidden; min-height:48px; width:100%; border-radius:12px;
      border:1px solid var(--lab-border); background:var(--lab-bg); color:var(--lab-ink);
      font:600 .92rem/1 inherit; cursor:pointer; user-select:none; -webkit-user-select:none; box-shadow:none;
      transition:transform .14s cubic-bezier(.23,1,.32,1);
    }}
    .hold-fill {{
      position:absolute; inset:0; background:var(--lab-accent); opacity:.22;
      transform-origin:left center; transform:scaleX(var(--p,0)); pointer-events:none;
    }}
    .hold-label {{ position:relative; z-index:1; }}
    .flip-wrap {{ perspective:900px; }}
    .flip-card {{
      position:relative; width:100%; min-height:96px; border:1px solid var(--lab-border); border-radius:14px;
      background:transparent; color:inherit; padding:0; cursor:pointer; box-shadow:none;
      transform-style:preserve-3d; transition:transform .42s cubic-bezier(.23,1,.32,1);
    }}
    .flip-card.is-flipped {{ transform:rotateY(180deg); }}
    .flip-face {{
      position:absolute; inset:0; backface-visibility:hidden; -webkit-backface-visibility:hidden;
      display:flex; flex-direction:column; justify-content:center; align-items:center; padding:12px; border-radius:14px;
      background:var(--lab-bg); color:var(--lab-ink); text-align:center;
    }}
    .flip-back {{ transform:rotateY(180deg); background:var(--lab-accent); color:#fff; }}
    .craft-lab[data-active-dna="raycast"] .flip-back {{ color:#090a0d; }}
    @media (hover:hover) and (pointer:fine) {{
      .dna-pill:hover {{ transform:translateY(-1px); }}
      .flip-card:hover:not(.is-flipped) {{ transform:translateY(-2px); }}
    }}

    @media (max-width:700px) {{
      main {{ padding:18px 16px 30px; overflow:hidden; }}
      header {{ grid-template-columns:1fr; gap:24px; padding-bottom:42px; }}
      h1 {{ font-size:clamp(3.2rem,17vw,5.6rem); }}
      .simulation-note {{ margin:-18px 0 26px; }}
      .direction-card {{ grid-template-columns:1fr; transform:none; box-shadow:6px 7px 0 color-mix(in srgb,var(--card-ink) 76%,transparent); }}
      .specimen {{ min-height:230px; }}
      dl div {{ grid-template-columns:1fr; gap:5px; }}
      .choose-direction {{ width:100%; }}
    }}
    @media (prefers-reduced-motion:reduce) {{ *,*::before,*::after {{ animation:none!important; transition:none!important; scroll-behavior:auto!important; }} }}
  </style>
</head>
<body>
  <main data-kind="{html.escape(request.kind)}">
    <header>
      <div><p class="kicker">ChatWeb · Advanced playground</p><h1>{title}</h1></div>
      <p class="brief">{brief}</p>
    </header>
{hardware_note}    <section class="directions" aria-label="扩展设计方向">{cards}
    </section>
    <section class="craft-lab" id="craft-lab" data-active-dna="apple" aria-label="交互工艺手感实验室">
      <div class="craft-head">
        <div>
          <p class="craft-kicker">Craft Lab · 零依赖物理微交互实验室</p>
          <h2>选大厂设计基因 &amp; 摸一摸物理手感</h2>
          <p class="craft-sub">以下 6 套配色材质与 4 个微交互完全基于原生 CSS 与几十行 JS 实现，无任何外部依赖，可直接复用到单文件教学网页与硬件控制台。</p>
        </div>
        <span class="craft-num" id="craft-dna-label">当前基因：apple（瓷白双材质）</span>
      </div>
      <div class="dna-pills" role="group" aria-label="设计基因切换">
        <button type="button" class="dna-pill" data-dna="apple" aria-pressed="true">Apple · 瓷白对比</button>
        <button type="button" class="dna-pill" data-dna="linear" aria-pressed="false">Linear · 极夜精密</button>
        <button type="button" class="dna-pill" data-dna="raycast" aria-pressed="false">Raycast · 极速面板</button>
        <button type="button" class="dna-pill" data-dna="stripe" aria-pressed="false">Stripe · 清晰数据</button>
        <button type="button" class="dna-pill" data-dna="airbnb" aria-pressed="false">Airbnb · 亲和活动</button>
        <button type="button" class="dna-pill" data-dna="oura" aria-pressed="false">Oura · 暖米棉纸</button>
      </div>
      <div class="craft-grid">
        <div class="craft-cell">
          <div>
            <h3>1. 果冻弹簧开关（Squish Switch）</h3>
            <p>按下微拉伸，松手过冲回弹；适合模拟开关、音效开关。</p>
          </div>
          <button type="button" class="squish-switch" id="craft-switch" role="switch" aria-checked="false">
            <span class="squish-track"><span class="squish-knob"></span></span>
            <span id="craft-switch-text">已关闭</span>
          </button>
        </div>
        <div class="craft-cell">
          <div>
            <h3>2. 橡皮筋分段控制器（Segment）</h3>
            <p>滑块丝滑跨档位移动；适合档位切换或舵机角度预设。</p>
          </div>
          <div class="seg-bar" role="tablist" aria-label="档位切换">
            <span class="seg-thumb" id="craft-seg-thumb"></span>
            <button type="button" class="seg-btn" role="tab" data-idx="0" aria-selected="true">0°</button>
            <button type="button" class="seg-btn" role="tab" data-idx="1" aria-selected="false">90°</button>
            <button type="button" class="seg-btn" role="tab" data-idx="2" aria-selected="false">180°</button>
          </div>
        </div>
        <div class="craft-cell">
          <div>
            <h3>3. 长按蓄力安全按钮（Hold-to-Confirm）</h3>
            <p>按住 1.2 秒蓄满才触发复位/烧录，防止课堂误触。</p>
          </div>
          <button type="button" class="hold-btn" id="craft-hold">
            <span class="hold-fill"></span>
            <span class="hold-label" id="craft-hold-label">按住 1.2 秒确认（已触发 <span class="craft-num" id="craft-hold-count">0</span> 次）</span>
          </button>
        </div>
        <div class="craft-cell">
          <div>
            <h3>4. 3D 弹簧双面翻卡（Flip Card）</h3>
            <p>正面问题、背面引脚答案，支持键盘与触屏翻转。</p>
          </div>
          <div class="flip-wrap">
            <button type="button" class="flip-card" id="craft-flip" aria-pressed="false">
              <span class="flip-face"><strong>点击翻面查看引脚</strong><small>Arduino Nano I2C 总线</small></span>
              <span class="flip-face flip-back"><strong>SDA = A4 · SCL = A5</strong><small>需共地并配 4.7kΩ 上拉</small></span>
            </button>
          </div>
        </div>
      </div>
    </section>
    <p class="selection" id="selection-status" role="status" aria-live="polite">还没有选择方向</p>
  </main>
  <script>
    const buttons=[...document.querySelectorAll('.choose-direction')];
    const status=document.querySelector('#selection-status');
    buttons.forEach((button)=>button.addEventListener('click',()=>{{
      buttons.forEach((candidate)=>candidate.setAttribute('aria-pressed',String(candidate===button)));
      const name=button.closest('.direction-card').querySelector('h2').textContent;
      status.textContent=`已选择：${{name}}。下一步会先生成这一版。`;
    }}));

    const DNA_MAP={{
      apple:{{label:'apple（瓷白双材质）',bg:'#ffffff',surface:'#f5f5f7',ink:'#1d1d1f',accent:'#0066cc',border:'rgba(29,29,31,.14)',radius:'20px',shadow:'0 16px 36px rgba(29,29,31,.10)'}},
      linear:{{label:'linear（极夜精密）',bg:'#0b0c10',surface:'#13151b',ink:'#f4f6f8',accent:'#5e6ad2',border:'#242834',radius:'16px',shadow:'0 18px 42px rgba(0,0,0,.45)'}},
      raycast:{{label:'raycast（极速面板）',bg:'#090a0d',surface:'#121417',ink:'#f7f8f8',accent:'#ffffff',border:'#26292e',radius:'10px',shadow:'0 12px 28px rgba(0,0,0,.38)'}},
      stripe:{{label:'stripe（清晰数据）',bg:'#f6f9fc',surface:'#ffffff',ink:'#0d253d',accent:'#533afd',border:'rgba(13,37,61,.14)',radius:'14px',shadow:'0 16px 32px rgba(13,37,61,.12)'}},
      airbnb:{{label:'airbnb（亲和活动）',bg:'#ffffff',surface:'#fafafa',ink:'#222222',accent:'#ff385c',border:'#dddddd',radius:'18px',shadow:'0 12px 28px rgba(0,0,0,.09)'}},
      oura:{{label:'oura（暖米棉纸）',bg:'#f7f1e8',surface:'#ffffff',ink:'#24211c',accent:'#2a72de',border:'#e1dcd3',radius:'22px',shadow:'0 14px 30px rgba(72,54,32,.10)'}}
    }};
    const lab=document.getElementById('craft-lab');
    const dnaLabel=document.getElementById('craft-dna-label');
    const dnaBtns=[...document.querySelectorAll('.dna-pill')];
    dnaBtns.forEach((btn)=>btn.addEventListener('click',()=>{{
      const key=btn.dataset.dna; const cfg=DNA_MAP[key]; if(!cfg)return;
      dnaBtns.forEach((b)=>b.setAttribute('aria-pressed',String(b===btn)));
      lab.dataset.activeDna=key;
      lab.style.setProperty('--lab-bg',cfg.bg);
      lab.style.setProperty('--lab-surface',cfg.surface);
      lab.style.setProperty('--lab-ink',cfg.ink);
      lab.style.setProperty('--lab-accent',cfg.accent);
      lab.style.setProperty('--lab-border',cfg.border);
      lab.style.setProperty('--lab-radius',cfg.radius);
      lab.style.setProperty('--lab-shadow',cfg.shadow);
      dnaLabel.textContent='当前基因：'+cfg.label;
    }}));

    const sw=document.getElementById('craft-switch');
    const swText=document.getElementById('craft-switch-text');
    sw.addEventListener('click',()=>{{
      const next=sw.getAttribute('aria-checked')!=='true';
      sw.setAttribute('aria-checked',String(next));
      swText.textContent=next?'已开启':'已关闭';
    }});

    const segBtns=[...document.querySelectorAll('.seg-btn')];
    const segThumb=document.getElementById('craft-seg-thumb');
    segBtns.forEach((btn)=>btn.addEventListener('click',()=>{{
      const idx=Number(btn.dataset.idx||0);
      segBtns.forEach((b)=>b.setAttribute('aria-selected',String(b===btn)));
      segThumb.style.transform=`translateX(${{idx*100}}%)`;
    }}));

    const holdBtn=document.getElementById('craft-hold');
    const holdCountEl=document.getElementById('craft-hold-count');
    let holdRaf=0,holdStart=0,holdCount=0;
    const cancelHold=()=>{{ cancelAnimationFrame(holdRaf); holdBtn.style.setProperty('--p','0'); }};
    holdBtn.addEventListener('pointerdown',()=>{{
      holdStart=performance.now();
      const tick=(now)=>{{
        const p=Math.min(1,(now-holdStart)/1200);
        holdBtn.style.setProperty('--p',p.toFixed(3));
        if(p>=1){{ holdCount+=1; holdCountEl.textContent=String(holdCount); cancelHold(); return; }}
        holdRaf=requestAnimationFrame(tick);
      }};
      holdRaf=requestAnimationFrame(tick);
    }});
    holdBtn.addEventListener('pointerup',cancelHold);
    holdBtn.addEventListener('pointerleave',cancelHold);
    holdBtn.addEventListener('pointercancel',cancelHold);

    const flip=document.getElementById('craft-flip');
    flip.addEventListener('click',()=>{{
      const flipped=flip.classList.toggle('is-flipped');
      flip.setAttribute('aria-pressed',String(flipped));
    }});
  </script>
</body>
</html>
'''


def generate_playground(request: PlaygroundRequest, output: Path) -> GeneratedPlayground:
    advanced = validate_advanced_flag(request.advanced)
    if not advanced:
        raise ValueError("playground requires explicit advanced opt-in")
    directions = suggest_directions(request.kind, advanced=True)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(_render(request, directions), encoding="utf-8")
    return GeneratedPlayground(
        path=output,
        direction_ids=tuple(direction.id for direction in directions),
        evidence={
            "generated": "verified",
            "browser_interaction": "unverified",
            "hardware_connectivity": (
                "unverified" if request.kind == "hardware-interface" else "not_applicable"
            ),
            "physical_effect": (
                "unverified" if request.kind == "hardware-interface" else "not_applicable"
            ),
        },
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate an opt-in advanced ChatWeb direction playground."
    )
    parser.add_argument(
        "--kind",
        choices=("classroom-tool", "hardware-interface", "mini-game"),
        default=None,
    )
    parser.add_argument("--title", default=None)
    parser.add_argument("--brief", default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument(
        "--advanced",
        action="store_true",
        help="Required explicit opt-in for the expanded playground.",
    )
    parser.add_argument("--request-json", default=None, help="Optional JSON request object or '-' for stdin.")
    parser.add_argument("--request-file", default=None, help="Optional UTF-8 JSON request file path.")
    args = parser.parse_args(argv)
    if args.request_json is not None or args.request_file is not None:
        payload = load_json_object(inline_json=args.request_json, file_path=args.request_file)
        kind = str(payload["kind"])
        title = str(payload["title"])
        brief = str(payload["brief"])
        advanced = bool(payload.get("advanced", False) or args.advanced)
        output = Path(str(args.output or payload["output"]))
    else:
        if not (args.kind and args.title and args.brief and args.output and args.advanced):
            parser.error("--kind, --title, --brief, --output, and --advanced are required unless using --request-json/--request-file")
        kind = args.kind
        title = args.title
        brief = args.brief
        advanced = args.advanced
        output = args.output
    result = generate_playground(
        PlaygroundRequest(
            kind=kind,
            title=title,
            brief=brief,
            advanced=advanced,
        ),
        output,
    )
    print(json.dumps({**asdict(result), "path": str(result.path)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
