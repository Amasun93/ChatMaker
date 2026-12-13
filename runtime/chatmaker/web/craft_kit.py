"""Zero-CDN native Design DNA tokens and physical micro-interaction primitives for ChatWeb.

Distilled from internal UI craft assets (`_shared/craft/` & `dawei-ui-craft`) into
dependency-free CSS + vanilla JS fragments ready for single-file offline HTML output.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DesignDna:
    id: str
    label: str
    css_vars: str


_CRAFT_BASE_CSS = """
  :root {
    --craft-ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --craft-ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
    --craft-ease-spring: cubic-bezier(0.2, 1.25, 0.4, 1);
  }
  .craft-num, output, [data-craft-num] {
    font-variant-numeric: tabular-nums;
  }
  .craft-press {
    transition: transform 0.16s var(--craft-ease-out), box-shadow 0.16s var(--craft-ease-out);
  }
  .craft-press:active {
    transform: scale(0.97);
  }
  @media (hover: hover) and (pointer: fine) {
    .craft-press:hover {
      transform: translateY(-2px);
    }
  }
"""

_DNA_CATALOG: dict[str, DesignDna] = {
    "apple": DesignDna(
        id="apple",
        label="瓷白双材质台",
        css_vars=(
            "--dna-bg:#f5f5f7;--dna-surface:#ffffff;--dna-surface-2:#fafafc;"
            "--dna-ink:#1d1d1f;--dna-muted:#6e6e73;--dna-accent:#0066cc;"
            "--dna-accent-ink:#ffffff;--dna-border:rgba(0,0,0,0.08);"
            "--dna-shadow:0 12px 32px rgba(0,0,0,0.09);--dna-radius:20px;"
        ),
    ),
    "linear": DesignDna(
        id="linear",
        label="暗夜精密仪器",
        css_vars=(
            "--dna-bg:#080a12;--dna-surface:#11131b;--dna-surface-2:#181a24;"
            "--dna-ink:#f4f6fb;--dna-muted:#9aa3b8;--dna-accent:#5e6ad2;"
            "--dna-accent-ink:#ffffff;--dna-border:rgba(255,255,255,0.1);"
            "--dna-shadow:0 24px 48px -24px rgba(0,0,0,0.75),inset 0 1px 0 rgba(255,255,255,0.08);"
            "--dna-radius:16px;"
        ),
    ),
    "raycast": DesignDna(
        id="raycast",
        label="极速命令面板",
        css_vars=(
            "--dna-bg:#090a0d;--dna-surface:#121417;--dna-surface-2:#181a1f;"
            "--dna-ink:#ffffff;--dna-muted:#9ca3af;--dna-accent:#ffffff;"
            "--dna-accent-ink:#090a0d;--dna-border:rgba(255,255,255,0.14);"
            "--dna-shadow:0 20px 44px -18px rgba(0,0,0,0.8);--dna-radius:12px;"
        ),
    ),
    "stripe": DesignDna(
        id="stripe",
        label="清晰数据网格",
        css_vars=(
            "--dna-bg:#f6f9fc;--dna-surface:#ffffff;--dna-surface-2:#eef3f9;"
            "--dna-ink:#0d253d;--dna-muted:#4f647a;--dna-accent:#533afd;"
            "--dna-accent-ink:#ffffff;--dna-border:#dce4ee;"
            "--dna-shadow:0 16px 36px -20px rgba(13,37,61,0.22);--dna-radius:14px;"
        ),
    ),
    "airbnb": DesignDna(
        id="airbnb",
        label="友好活动卡片",
        css_vars=(
            "--dna-bg:#fffcf7;--dna-surface:#ffffff;--dna-surface-2:#fafafa;"
            "--dna-ink:#222222;--dna-muted:#5e5e5e;--dna-accent:#e03152;"
            "--dna-accent-ink:#ffffff;--dna-border:#dddddd;"
            "--dna-shadow:0 12px 28px rgba(0,0,0,0.08);--dna-radius:18px;"
        ),
    ),
    "oura": DesignDna(
        id="oura",
        label="暖米棉纸手账",
        css_vars=(
            "--dna-bg:#f7f1e8;--dna-surface:#ffffff;--dna-surface-2:#f0e8dc;"
            "--dna-ink:#1c2520;--dna-muted:#546159;--dna-accent:#2463c9;"
            "--dna-accent-ink:#ffffff;--dna-border:#ddd3c4;"
            "--dna-shadow:0 14px 30px -16px rgba(40,32,20,0.18);--dna-radius:18px;"
        ),
    ),
}

_DIRECTION_TO_DNA = {
    "editorial-signal": "linear",
    "tactile-spark": "airbnb",
    "quiet-focus": "oura",
    "field-notebook": "oura",
    "stage-cue": "linear",
    "device-console": "linear",
    "tactile-control": "raycast",
    "field-monitor": "stripe",
    "flight-deck": "raycast",
    "botanical-lab": "apple",
}

_PRIMITIVE_CSS: dict[str, str] = {
    "squish-switch": """
  .craft-switch { position:relative; display:inline-flex; align-items:center; gap:10px; min-height:44px; padding:6px 12px; border:1px solid var(--dna-border,rgba(127,127,127,.25)); border-radius:999px; background:var(--dna-surface,rgba(255,255,255,.08)); color:inherit; cursor:pointer; font:600 .86rem/1 inherit; }
  .craft-switch__track { position:relative; width:44px; height:24px; border-radius:999px; background:rgba(127,127,127,.35); transition:background-color .2s var(--craft-ease-out); }
  .craft-switch__thumb { position:absolute; top:3px; left:3px; width:18px; height:18px; border-radius:50%; background:#fff; box-shadow:0 2px 6px rgba(0,0,0,.25); transition:transform .24s var(--craft-ease-spring); }
  .craft-switch[aria-checked="true"] .craft-switch__track { background:var(--dna-accent,#075d59); }
  .craft-switch[aria-checked="true"] .craft-switch__thumb { transform:translateX(20px); }
  .craft-switch:active .craft-switch__thumb { transform:scaleX(1.14) scaleY(.9); }
  .craft-switch[aria-checked="true"]:active .craft-switch__thumb { transform:translateX(20px) scaleX(1.14) scaleY(.9); }
""",
    "rubber-segment": """
  .craft-segment { position:relative; display:inline-grid; grid-auto-flow:column; grid-auto-columns:1fr; gap:4px; padding:4px; border-radius:12px; border:1px solid var(--dna-border,rgba(127,127,127,.25)); background:rgba(127,127,127,.12); }
  .craft-segment button { position:relative; z-index:1; min-height:36px; min-width:56px; padding:6px 12px; border:0; border-radius:8px; background:transparent; color:inherit; font:600 .8rem/1.1 inherit; cursor:pointer; transition:color .18s var(--craft-ease-out), transform .14s var(--craft-ease-out); }
  .craft-segment button[aria-selected="true"] { background:var(--dna-accent,#5e6ad2); color:var(--dna-accent-ink,#fff); box-shadow:0 4px 12px rgba(0,0,0,.2); }
  .craft-segment button:active { transform:scale(0.97); }
""",
    "hold-button": """
  .craft-hold { position:relative; overflow:hidden; display:inline-flex; align-items:center; justify-content:center; min-height:44px; padding:10px 16px; border:1px solid var(--dna-border,rgba(255,255,255,.22)); border-radius:12px; background:transparent; color:inherit; font:600 .84rem/1 inherit; cursor:pointer; user-select:none; touch-action:manipulation; transition:transform .16s var(--craft-ease-out); }
  .craft-hold::before { content:""; position:absolute; inset:0; background:var(--dna-accent,#5e6ad2); opacity:.24; transform-origin:left center; transform:scaleX(var(--hold-progress,0)); pointer-events:none; }
  .craft-hold:active { transform:scale(0.97); }
""",
    "slide-commit": """
  .craft-slide { position:relative; height:48px; padding:4px; border-radius:999px; border:1px solid var(--dna-border,rgba(127,127,127,.28)); background:rgba(127,127,127,.14); display:flex; align-items:center; touch-action:none; user-select:none; }
  .craft-slide__knob { width:40px; height:40px; border-radius:50%; background:var(--dna-accent,#5e6ad2); color:var(--dna-accent-ink,#fff); display:grid; place-items:center; font-weight:700; cursor:grab; transition:transform .24s var(--craft-ease-spring); }
  .craft-slide[data-dragging="1"] .craft-slide__knob { transition:none; cursor:grabbing; }
  .craft-slide__label { flex:1; text-align:center; font-size:.82rem; font-weight:600; opacity:.82; pointer-events:none; }
""",
    "flip-card": """
  .craft-flip { perspective:900px; cursor:pointer; }
  .craft-flip__inner { position:relative; transform-style:preserve-3d; transition:transform .52s var(--craft-ease-out); }
  .craft-flip[data-flipped="1"] .craft-flip__inner { transform:rotateY(180deg); }
  .craft-flip__face { backface-visibility:hidden; }
  .craft-flip__back { position:absolute; inset:0; transform:rotateY(180deg); }
""",
    "split-flap": """
  .craft-flap { display:inline-block; padding:2px 6px; border-radius:8px; font-variant-numeric:tabular-nums; transition:transform .18s var(--craft-ease-out); }
  .craft-flap[data-tick="1"] { transform:translateY(-2px) scale(1.04); }
""",
    "spotlight-card": """
  .craft-spotlight { position:relative; overflow:hidden; }
  .craft-spotlight::after { content:""; position:absolute; inset:0; pointer-events:none; opacity:0; background:radial-gradient(240px circle at var(--spot-x,50%) var(--spot-y,50%), rgba(255,255,255,.14), transparent 70%); transition:opacity .2s var(--craft-ease-out); }
  @media (hover: hover) and (pointer: fine) { .craft-spotlight:hover::after { opacity:1; } }
""",
}

_PRIMITIVE_JS: dict[str, str] = {
    "squish-switch": """
    document.querySelectorAll('.craft-switch').forEach((btn)=>{
      btn.addEventListener('click',()=>{
        const next=btn.getAttribute('aria-checked')!=='true';
        btn.setAttribute('aria-checked',String(next));
        btn.dispatchEvent(new CustomEvent('craft:change',{detail:{checked:next}}));
      });
    });
""",
    "rubber-segment": """
    document.querySelectorAll('.craft-segment').forEach((bar)=>{
      bar.querySelectorAll('button').forEach((opt)=>{
        opt.addEventListener('click',()=>{
          bar.querySelectorAll('button').forEach((b)=>b.setAttribute('aria-selected','false'));
          opt.setAttribute('aria-selected','true');
          bar.dispatchEvent(new CustomEvent('craft:change',{detail:{value:opt.dataset.value||opt.textContent}}));
        });
      });
    });
""",
    "hold-button": """
    document.querySelectorAll('.craft-hold').forEach((btn)=>{
      let raf=0,t0=0,done=false;
      const ms=Number(btn.dataset.holdMs||1100);
      const stop=()=>{ cancelAnimationFrame(raf); btn.style.setProperty('--hold-progress','0'); };
      const tick=(now)=>{
        const p=Math.min(1,(now-t0)/ms);
        btn.style.setProperty('--hold-progress',String(p));
        if(p>=1){ done=true; btn.dispatchEvent(new CustomEvent('craft:holdcomplete',{bubbles:true})); stop(); return; }
        raf=requestAnimationFrame(tick);
      };
      btn.addEventListener('pointerdown',(e)=>{ if(e.button!==0) return; done=false; t0=performance.now(); raf=requestAnimationFrame(tick); });
      ['pointerup','pointercancel','pointerleave'].forEach((ev)=>btn.addEventListener(ev,()=>{ if(!done) stop(); }));
    });
""",
    "slide-commit": """
    document.querySelectorAll('.craft-slide').forEach((rail)=>{
      const knob=rail.querySelector('.craft-slide__knob'); if(!knob) return;
      let startX=0,dx=0,dragging=false;
      const maxX=()=>Math.max(1,rail.clientWidth-knob.offsetWidth-8);
      rail.addEventListener('pointerdown',(e)=>{ dragging=true; startX=e.clientX; rail.dataset.dragging='1'; knob.setPointerCapture(e.pointerId); });
      rail.addEventListener('pointermove',(e)=>{ if(!dragging) return; dx=Math.max(0,Math.min(maxX(),e.clientX-startX)); knob.style.transform=`translateX(${dx}px)`; });
      const end=()=>{ if(!dragging) return; dragging=false; rail.dataset.dragging='0'; if(dx>=maxX()*0.82){ knob.style.transform=`translateX(${maxX()}px)`; rail.dispatchEvent(new CustomEvent('craft:commit',{bubbles:true})); } else { knob.style.transform='translateX(0px)'; } dx=0; };
      ['pointerup','pointercancel'].forEach((ev)=>rail.addEventListener(ev,end));
    });
""",
    "flip-card": """
    document.querySelectorAll('.craft-flip').forEach((card)=>{
      card.addEventListener('click',()=>{ card.dataset.flipped=card.dataset.flipped==='1'?'0':'1'; });
    });
""",
    "split-flap": "",
    "spotlight-card": """
    document.querySelectorAll('.craft-spotlight').forEach((el)=>{
      el.addEventListener('pointermove',(e)=>{ const r=el.getBoundingClientRect(); el.style.setProperty('--spot-x',`${e.clientX-r.left}px`); el.style.setProperty('--spot-y',`${e.clientY-r.top}px`); });
    });
""",
}


def list_dnas() -> tuple[DesignDna, ...]:
    return tuple(_DNA_CATALOG.values())


def list_primitives() -> tuple[str, ...]:
    return tuple(_PRIMITIVE_CSS.keys())


def dna_for_direction(direction_id: str) -> DesignDna:
    dna_id = _DIRECTION_TO_DNA.get(direction_id, "apple")
    return _DNA_CATALOG[dna_id]


def render_craft_bundle(
    *,
    dna: str = "apple",
    primitives: tuple[str, ...] = (),
) -> tuple[str, str]:
    """Return dependency-free (css, js) fragments for a chosen Design DNA and primitives."""
    dna_obj = _DNA_CATALOG.get(dna)
    if dna_obj is None:
        raise ValueError(f"unknown craft DNA: {dna!r}")

    css_parts = [f":root {{ {dna_obj.css_vars} }}", _CRAFT_BASE_CSS.strip()]
    js_parts: list[str] = []
    for name in primitives:
        if name not in _PRIMITIVE_CSS:
            raise ValueError(f"unknown craft primitive: {name!r}")
        css_snippet = _PRIMITIVE_CSS[name].strip()
        if css_snippet:
            css_parts.append(css_snippet)
        js_snippet = _PRIMITIVE_JS[name].strip()
        if js_snippet:
            js_parts.append(js_snippet)

    return "\n".join(css_parts), "\n".join(js_parts)
