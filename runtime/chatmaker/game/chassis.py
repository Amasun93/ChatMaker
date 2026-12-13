"""T0 six playable discipline chassis HTML renderer and deterministic __CM__ simulation runtime."""

from __future__ import annotations

import html
import json
from typing import Any

from .planner import CHASSIS_CATALOG, KnowledgeGamePlan
from .style_packs import get_style_pack

_CHASSIS_META = {item["id"]: item for item in CHASSIS_CATALOG}

_CHASSIS_CONTROLS: dict[str, dict[str, Any]] = {
    "conveyor-sort": {
        "ruleAction": "accept",
        "ruleLabel": "放行合规律样本",
        "altAction": "reject",
        "altLabel": "拦截异常样本",
        "trapAction": "pass_trap",
        "trapLabel": "误放反例陷阱",
        "hint": "沿传送带甄别样本：合规样本放行得分，误区样本拦截加连击；误放反例会损伤产线稳态。",
    },
    "circuit-flow": {
        "ruleAction": "route_safe",
        "ruleLabel": "合上稳态通路闸",
        "altAction": "reset_breaker",
        "altLabel": "复位过载保护器",
        "trapAction": "overload_branch",
        "trapLabel": "强并短接过载支路",
        "hint": "控制回路节点闸刀：构建额定安全通路点亮负载，避免直接短接引发过载跳闸。",
    },
    "balance-scale": {
        "ruleAction": "match_torque",
        "ruleLabel": "按力臂比例配平",
        "altAction": "shift_fulcrum",
        "altLabel": "微调支点位置",
        "trapAction": "ignore_arm",
        "trapLabel": "只堆重量不看力臂",
        "hint": "天平两边不仅看质量，更看质量 × 力臂乘积；忽略力臂盲目加码会让横梁瞬间失衡。",
    },
    "timing-wave": {
        "ruleAction": "align_phase",
        "ruleLabel": "同相共振窗口触发",
        "altAction": "pulse_now",
        "altLabel": "实时节拍捕获",
        "trapAction": "rush_offbeat",
        "trapLabel": "反相强行脉冲",
        "hint": "观察周期波峰值进入共振安全带时触发叠加；反相乱点会造成波形对消衰减。",
    },
    "card-duel": {
        "ruleAction": "counter_rule",
        "ruleLabel": "打出对症规律牌",
        "altAction": "cycle_hand",
        "altLabel": "重构观测手牌",
        "trapAction": "play_misconception",
        "trapLabel": "打出直觉误区牌",
        "hint": "针对场上的异变情境打出对应规律牌化解危机；盲从表面直觉牌会触发系统反噬。",
    },
    "tower-guard": {
        "ruleAction": "deploy_guard",
        "ruleLabel": "部署克制防线单元",
        "altAction": "boost_shield",
        "altLabel": "加固核心护盾",
        "trapAction": "deploy_mismatch",
        "trapLabel": "投放错误克制单元",
        "hint": "看清来袭波次属性再沿防线布防；错配单元不仅无效，还会放大后续冲击波。",
    },
}


def render_game_html(
    *,
    title: str,
    topic: str,
    role_verb: str,
    normal_rule: str,
    misconception_trap: str,
    plan: KnowledgeGamePlan,
) -> str:
    """Render a zero-CDN, single-file playable knowledge game HTML."""
    style = get_style_pack(plan.style_id)
    chassis = _CHASSIS_META[plan.chassis_id]
    ctrl = _CHASSIS_CONTROLS[plan.chassis_id]

    esc_title = html.escape(title)
    esc_topic = html.escape(topic)
    esc_verb = html.escape(role_verb or chassis["verb"])
    esc_rule = html.escape(normal_rule or "遵循核心规律操作即可积累连击与稳态分。")
    esc_trap = html.escape(misconception_trap or "落入直觉误区会立刻消耗系统稳态值。")
    esc_hint = html.escape(ctrl["hint"])

    config_json = json.dumps(
        {
            "title": title,
            "topic": topic,
            "roleVerb": role_verb or chassis["verb"],
            "normalRule": normal_rule or "遵循核心规律操作即可积累连击与稳态分。",
            "misconceptionTrap": misconception_trap or "落入直觉误区会立刻消耗系统稳态值。",
            "chassisId": plan.chassis_id,
            "chassisName": chassis["name"],
            "styleId": style.id,
            "styleName": style.name,
            "audioWaveform": style.audio_waveform,
            "audioBaseHz": style.audio_base_hz,
            "controls": ctrl,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc_title} · ChatGame</title>
  <style>
    :root {{
      {style.vars_css}
      --cg-font: 'HarmonyOS Sans SC', 'PingFang SC', 'Microsoft YaHei', system-ui, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: var(--cg-bg);
      color: var(--cg-ink);
      font-family: var(--cg-font);
      min-height: 100%;
      overflow-x: hidden;
    }}
    .cg-shell {{
      width: 100%;
      max-width: 960px;
      margin: 0 auto;
      padding: 12px 14px 20px;
      display: grid;
      gap: 12px;
    }}
    .cg-head {{
      background: var(--cg-surface);
      border: 2px solid var(--cg-border);
      border-radius: var(--cg-radius);
      box-shadow: var(--cg-shadow);
      padding: 12px 14px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }}
    .cg-title-group {{ display: grid; gap: 4px; min-width: 0; }}
    .cg-badges {{ display: flex; flex-wrap: wrap; gap: 6px; font-size: 12px; }}
    .cg-badge {{
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      border: 1px solid var(--cg-border);
      color: var(--cg-accent);
      font-weight: 700;
      letter-spacing: 0.02em;
    }}
    h1 {{
      margin: 0;
      font-size: clamp(18px, 3.2vw, 24px);
      line-height: 1.25;
      word-break: break-word;
    }}
    .cg-sub {{
      margin: 0;
      font-size: 13px;
      color: var(--cg-muted);
      line-height: 1.45;
    }}
    .cg-hud {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 8px;
    }}
    .cg-stat {{
      background: var(--cg-surface);
      border: 2px solid var(--cg-border);
      border-radius: var(--cg-radius);
      padding: 8px 10px;
      display: grid;
      gap: 2px;
    }}
    .cg-stat-label {{ font-size: 11px; color: var(--cg-muted); }}
    .cg-stat-val {{
      font-size: 20px;
      font-weight: 800;
      font-variant-numeric: tabular-nums;
      line-height: 1.2;
    }}
    .cg-stage-wrap {{
      background: var(--cg-surface);
      border: 2px solid var(--cg-border);
      border-radius: var(--cg-radius);
      box-shadow: var(--cg-shadow);
      padding: 10px;
      display: grid;
      gap: 10px;
    }}
    canvas#stage {{
      width: 100%;
      height: auto;
      aspect-ratio: 16 / 9;
      display: block;
      border-radius: calc(var(--cg-radius) - 4px);
      touch-action: manipulation;
    }}
    .cg-feedback {{
      min-height: 44px;
      padding: 8px 12px;
      border-radius: 8px;
      border: 1px solid var(--cg-border);
      background: rgba(127, 127, 127, 0.08);
      font-size: 13px;
      line-height: 1.45;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}
    .cg-feedback[data-tone="good"] {{ border-color: var(--cg-good); color: var(--cg-good); font-weight: 600; }}
    .cg-feedback[data-tone="bad"] {{ border-color: var(--cg-bad); color: var(--cg-bad); font-weight: 700; }}
    .cg-actions {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 8px;
    }}
    .cg-btn {{
      appearance: none;
      min-height: 44px;
      border: 2px solid var(--cg-border);
      border-radius: var(--cg-radius);
      background: var(--cg-surface);
      color: var(--cg-ink);
      font: inherit;
      font-size: 14px;
      font-weight: 700;
      padding: 11px 12px;
      cursor: pointer;
      transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.14s ease, background-color 0.14s ease;
    }}
    .cg-btn-primary {{
      background: var(--cg-accent);
      color: #141820;
      border-color: var(--cg-accent);
    }}
    .cg-btn-trap {{
      border-color: var(--cg-bad);
      color: var(--cg-bad);
    }}
    .cg-btn:active {{ transform: scale(0.96); }}
    @media (hover: hover) {{
      .cg-btn:hover {{ border-color: var(--cg-accent); }}
    }}
    .cg-rules {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 8px;
    }}
    .cg-rule-card {{
      background: var(--cg-surface);
      border: 1px solid var(--cg-border);
      border-radius: var(--cg-radius);
      padding: 10px 12px;
      font-size: 12px;
      line-height: 1.5;
    }}
    .cg-rule-card strong {{ display: block; margin-bottom: 3px; font-size: 13px; }}
    @media (max-width: 520px) {{
      .cg-hud {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .cg-btn {{ transition: none; }}
    }}
  </style>
</head>
<body>
  <main class="cg-shell" data-specialist="chatgame" data-chassis="{plan.chassis_id}" data-style="{style.id}">
    <header class="cg-head">
      <div class="cg-title-group">
        <div class="cg-badges">
          <span class="cg-badge">ChatGame · {html.escape(chassis['name'])}</span>
          <span class="cg-badge">{html.escape(style.name)}</span>
          <span class="cg-badge">知识点：{esc_topic}</span>
        </div>
        <h1>{esc_title}</h1>
        <p class="cg-sub">{esc_verb} — {esc_hint}</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button id="btn-sound" class="cg-btn" type="button" aria-pressed="true">音效：开</button>
        <button id="btn-reset" class="cg-btn" type="button">重开一局</button>
      </div>
    </header>

    <section class="cg-hud" aria-label="实时运行指标">
      <div class="cg-stat">
        <span class="cg-stat-label">规律得分</span>
        <span class="cg-stat-val" id="hud-score">0</span>
      </div>
      <div class="cg-stat">
        <span class="cg-stat-label">连续命中</span>
        <span class="cg-stat-val" id="hud-combo">0</span>
      </div>
      <div class="cg-stat">
        <span class="cg-stat-label">系统稳态</span>
        <span class="cg-stat-val" id="hud-integrity">3/3</span>
      </div>
      <div class="cg-stat">
        <span class="cg-stat-label">当前阶段</span>
        <span class="cg-stat-val" id="hud-phase">playing</span>
      </div>
    </section>

    <section class="cg-stage-wrap">
      <canvas id="stage" width="640" height="360" aria-label="交互玩法画布"></canvas>
      <div id="live-feedback" class="cg-feedback" role="status" aria-live="polite" data-tone="neutral">
        <span id="feedback-text">准备就绪：用规律驱动每次操作，切勿踩进直觉陷阱。</span>
        <span id="hud-ablation" style="font-variant-numeric:tabular-nums;font-size:12px;">正例 0 / 陷阱 0</span>
      </div>
      <div class="cg-actions">
        <button id="btn-rule" class="cg-btn cg-btn-primary" type="button" data-action="{html.escape(ctrl['ruleAction'])}">{html.escape(ctrl['ruleLabel'])}</button>
        <button id="btn-alt" class="cg-btn" type="button" data-action="{html.escape(ctrl['altAction'])}">{html.escape(ctrl['altLabel'])}</button>
        <button id="btn-trap" class="cg-btn cg-btn-trap" type="button" data-action="{html.escape(ctrl['trapAction'])}">{html.escape(ctrl['trapLabel'])}</button>
      </div>
    </section>

    <section class="cg-rules" aria-label="力学闭环与反例对比">
      <div class="cg-rule-card">
        <strong>正向机制（Rules inside mechanics）</strong>
        <span>{esc_rule}</span>
      </div>
      <div class="cg-rule-card">
        <strong>常见误区陷阱（Ablation Trap）</strong>
        <span>{esc_trap}</span>
      </div>
    </section>
  </main>

  <script>
  (() => {{
    const CFG = {config_json};
    const canvas = document.getElementById('stage');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('hud-score');
    const comboEl = document.getElementById('hud-combo');
    const integrityEl = document.getElementById('hud-integrity');
    const phaseEl = document.getElementById('hud-phase');
    const feedbackBox = document.getElementById('live-feedback');
    const feedbackText = document.getElementById('feedback-text');
    const ablationEl = document.getElementById('hud-ablation');
    const soundBtn = document.getElementById('btn-sound');

    let audioOn = true;
    let audioCtx = null;

    {style.painter_js}

    function playTone(kind) {{
      if (!audioOn) return;
      try {{
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        if (!audioCtx) audioCtx = new Ctx();
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = CFG.audioWaveform || 'triangle';
        const base = Number(CFG.audioBaseHz || 440);
        const freq = kind === 'good' ? base * 1.25 : kind === 'bad' ? base * 0.48 : base;
        osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
        gain.gain.setValueAtTime(0.08, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.16);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.17);
      }} catch (_) {{}}
    }}

    function lcg(seed) {{
      let s = (Number(seed) || 1) >>> 0;
      return () => {{
        s = (1664525 * s + 1013904223) >>> 0;
        return s / 4294967296;
      }};
    }}

    let rand = lcg(1);
    const state = {{
      seed: 1,
      tick: 0,
      score: 0,
      combo: 0,
      integrity: 3,
      maxIntegrity: 3,
      phase: 'playing',
      normalHits: 0,
      trapHits: 0,
      tone: 'neutral',
      message: '已进入规则闭环：等待首次操作。',
      chassisVars: {{}},
    }};

    function initChassisVars() {{
      const id = CFG.chassisId;
      if (id === 'conveyor-sort') {{
        state.chassisVars = {{
          beltX: 120,
          itemAccepts: true,
          itemLabel: '合规样本 #1',
          processed: 0,
        }};
      }} else if (id === 'circuit-flow') {{
        state.chassisVars = {{
          safeClosed: false,
          breakerTripped: false,
          currentAmp: 1.2,
        }};
      }} else if (id === 'balance-scale') {{
        state.chassisVars = {{
          leftTorque: 24,
          rightWeight: 6,
          rightArm: 3,
          tilt: -0.22,
        }};
      }} else if (id === 'timing-wave') {{
        state.chassisVars = {{
          wavePhase: 0.48,
          bandMin: 0.35,
          bandMax: 0.65,
          pulses: 0,
        }};
      }} else if (id === 'card-duel') {{
        state.chassisVars = {{
          threatLevel: 2,
          handCycle: 1,
          shield: 1,
        }};
      }} else {{
        state.chassisVars = {{
          waveNum: 1,
          waveX: 140,
          guards: 1,
          shield: 2,
        }};
      }}
    }}

    function legalActions() {{
      const c = CFG.controls;
      return [c.ruleAction, c.altAction, c.trapAction, 'tick'];
    }}

    function emitTelemetry(lastAction, outcome) {{
      try {{
        if (window.parent && window.parent !== window) {{
          window.parent.postMessage({{
            type: 'chatgame:telemetry',
            specialist: 'chatgame',
            chassisId: CFG.chassisId,
            styleId: CFG.styleId,
            topic: CFG.topic,
            action: lastAction,
            outcome,
            score: state.score,
            combo: state.combo,
            integrity: state.integrity,
            phase: state.phase,
            normalHits: state.normalHits,
            trapHits: state.trapHits,
          }}, '*');
        }}
      }} catch (_) {{}}
    }}

    function applyGood(points, msg) {{
      state.score += points;
      state.combo += 1;
      state.normalHits += 1;
      state.tone = 'good';
      state.message = msg;
      state.phase = state.score >= 100 ? 'mastered' : 'playing';
      playTone('good');
      emitTelemetry('rule', 'normal_hit');
    }}

    function applyTrap(msg) {{
      state.combo = 0;
      state.integrity = Math.max(0, state.integrity - 1);
      state.trapHits += 1;
      state.tone = 'bad';
      state.message = '误区反噬：' + msg + '（' + CFG.misconceptionTrap + '）';
      state.phase = state.integrity === 0 ? 'failed' : 'playing';
      playTone('bad');
      emitTelemetry('trap', 'misconception_hit');
    }}

    function step(action) {{
      if (state.phase === 'failed') {{
        state.message = '系统稳态耗尽，请点击「重开一局」重置训练。';
        renderAll();
        return getSnapshot();
      }}
      state.tick += 1;
      const cv = state.chassisVars;
      const id = CFG.chassisId;
      const c = CFG.controls;

      if (action === 'tick') {{
        if (id === 'conveyor-sort') cv.beltX = (cv.beltX + 36) % 520;
        if (id === 'timing-wave') cv.wavePhase = Number(((cv.wavePhase + 0.14) % 1).toFixed(2));
        if (id === 'tower-guard') cv.waveX = Math.min(540, cv.waveX + 28);
        renderAll();
        return getSnapshot();
      }}

      if (action === c.trapAction) {{
        if (id === 'circuit-flow') cv.breakerTripped = true;
        if (id === 'balance-scale') cv.tilt = 0.45;
        applyTrap(c.trapLabel);
        renderAll();
        return getSnapshot();
      }}

      if (id === 'conveyor-sort') {{
        if (action === 'accept') {{
          if (cv.itemAccepts) {{
            cv.processed += 1;
            cv.itemAccepts = rand() > 0.35;
            cv.itemLabel = cv.itemAccepts ? '合规样本 #' + (cv.processed + 1) : '误区伪装 #' + (cv.processed + 1);
            applyGood(20, '精准放行合规样本！' + CFG.normalRule);
          }} else {{
            cv.processed += 1;
            cv.itemAccepts = true;
            applyTrap('把误区伪装样本放进主线');
          }}
        }} else if (action === 'reject') {{
          if (!cv.itemAccepts) {{
            cv.processed += 1;
            cv.itemAccepts = true;
            cv.itemLabel = '合规样本 #' + (cv.processed + 1);
            applyGood(20, '成功拦截误区样本！');
          }} else {{
            applyGood(10, '复检分流完成，已切换到下一批待检样本。');
            cv.itemAccepts = false;
            cv.itemLabel = '误区伪装 #' + (cv.processed + 2);
          }}
        }}
      }} else if (id === 'circuit-flow') {{
        if (action === 'route_safe') {{
          cv.safeClosed = true;
          cv.breakerTripped = false;
          cv.currentAmp = 2.4;
          applyGood(20, '稳态支路导通，电流分配均衡！');
        }} else {{
          cv.breakerTripped = false;
          cv.currentAmp = 1.0;
          state.tone = 'neutral';
          state.message = '过载保护器已复位，可重新接通稳态支路。';
          playTone('neutral');
        }}
      }} else if (id === 'balance-scale') {{
        if (action === 'match_torque') {{
          cv.rightArm = 4;
          cv.tilt = 0;
          applyGood(20, '力矩配平成功：6 × 4 = 24！');
        }} else {{
          cv.rightArm = cv.rightArm >= 4 ? 3 : 4;
          cv.tilt = cv.rightArm === 4 ? 0 : -0.14;
          applyGood(10, '支点力臂已调节至 ' + cv.rightArm + ' 格。');
        }}
      }} else if (id === 'timing-wave') {{
        if (action === 'align_phase') {{
          cv.wavePhase = 0.5;
          cv.pulses += 1;
          applyGood(20, '精准锁相共振，能量同相放大！');
        }} else {{
          const inBand = cv.wavePhase >= cv.bandMin && cv.wavePhase <= cv.bandMax;
          if (inBand) {{
            cv.pulses += 1;
            applyGood(20, '实时共振窗口命中！');
          }} else {{
            applyTrap('错过窗口导致反相抵消');
          }}
        }}
      }} else if (id === 'card-duel') {{
        if (action === 'counter_rule') {{
          cv.threatLevel = Math.max(1, cv.threatLevel - 1);
          applyGood(20, '因果规律牌准确压制场上异变！');
        }} else {{
          cv.handCycle += 1;
          cv.shield += 1;
          applyGood(10, '重新抽换观测手牌（第 ' + cv.handCycle + ' 轮）。');
        }}
      }} else if (id === 'tower-guard') {{
        if (action === 'deploy_guard') {{
          cv.guards += 1;
          cv.waveNum += 1;
          cv.waveX = 120;
          applyGood(20, '克制防线精准拦截第 ' + (cv.waveNum - 1) + ' 波！');
        }} else {{
          cv.shield += 1;
          applyGood(10, '核心护盾能量提升至 ' + cv.shield + ' 格。');
        }}
      }}

      renderAll();
      return getSnapshot();
    }}

    function reset(seed) {{
      state.seed = Number(seed || 1);
      rand = lcg(state.seed);
      state.tick = 0;
      state.score = 0;
      state.combo = 0;
      state.integrity = state.maxIntegrity;
      state.phase = 'playing';
      state.normalHits = 0;
      state.trapHits = 0;
      state.tone = 'neutral';
      state.message = '已重置关卡：' + CFG.normalRule;
      initChassisVars();
      renderAll();
      return getSnapshot();
    }}

    function drawChassisScene() {{
      const w = canvas.width;
      const h = canvas.height;
      drawStyleBackdrop(ctx, w, h, state.tick);

      const id = CFG.chassisId;
      const cv = state.chassisVars;
      const stageInk = (CFG.styleId === 'ink-notebook' || CFG.styleId === 'clay-board') ? '#1f2a24' : '#f8fafc';
      ctx.save();
      ctx.font = 'bold 15px sans-serif';
      ctx.textAlign = 'center';

      if (id === 'conveyor-sort') {{
        ctx.fillStyle = 'rgba(127,127,127,0.22)';
        ctx.fillRect(60, 175, w - 120, 44);
        drawStyleToken(ctx, 180 + (cv.beltX % 260), 152, 22, cv.itemAccepts ? '#2ec4b6' : '#e63946', cv.itemAccepts ? 'good' : 'trap');
        ctx.fillStyle = stageInk;
        ctx.fillText(cv.itemLabel, w / 2, 255);
      }} else if (id === 'circuit-flow') {{
        ctx.strokeStyle = cv.breakerTripped ? '#e63946' : (cv.safeClosed ? '#00b489' : '#64748b');
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.moveTo(90, 180); ctx.lineTo(260, 180); ctx.lineTo(260, 120); ctx.lineTo(520, 120);
        ctx.stroke();
        drawStyleToken(ctx, 260, 120, 20, cv.safeClosed ? '#00b489' : '#ffb703', 'good');
        drawStyleToken(ctx, 520, 120, 24, cv.breakerTripped ? '#e63946' : '#38bdf8', cv.breakerTripped ? 'trap' : 'good');
        ctx.fillStyle = stageInk;
        ctx.fillText('回路电流 ' + cv.currentAmp.toFixed(1) + ' A · ' + (cv.breakerTripped ? '过载保护已跳闸' : '额定运行'), w / 2, 268);
      }} else if (id === 'balance-scale') {{
        ctx.save();
        ctx.translate(w / 2, 180);
        ctx.rotate(cv.tilt || 0);
        ctx.fillStyle = '#64748b';
        ctx.fillRect(-190, -8, 380, 16);
        drawStyleToken(ctx, -140, -34, 22, '#38bdf8', 'good');
        drawStyleToken(ctx, 140, -34, 22, cv.tilt === 0 ? '#52b788' : '#e63946', cv.tilt === 0 ? 'good' : 'trap');
        ctx.restore();
        ctx.fillStyle = stageInk;
        ctx.fillText('左力矩 ' + cv.leftTorque + ' vs 右侧配重 6 × 力臂 ' + cv.rightArm, w / 2, 278);
      }} else if (id === 'timing-wave') {{
        ctx.fillStyle = 'rgba(82, 183, 136, 0.22)';
        ctx.fillRect(w * 0.35, 90, w * 0.30, 160);
        ctx.strokeStyle = '#0284c7';
        ctx.lineWidth = 4;
        ctx.beginPath();
        for (let x = 60; x <= w - 60; x += 12) {{
          const y = 170 + Math.sin((x / 48) + state.tick * 0.5) * 44;
          if (x === 60) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }}
        ctx.stroke();
        drawStyleToken(ctx, w * cv.wavePhase, 170, 18, '#ffb703', 'good');
        ctx.fillStyle = stageInk;
        ctx.fillText('当前相位 ' + cv.wavePhase.toFixed(2) + '（安全带 0.35 - 0.65）', w / 2, 286);
      }} else if (id === 'card-duel') {{
        drawStyleToken(ctx, w * 0.32, 165, 28, '#e63946', 'trap');
        drawStyleToken(ctx, w * 0.68, 165, 28, '#52b788', 'good');
        ctx.fillStyle = stageInk;
        ctx.fillText('异变压力 ' + cv.threatLevel + ' · 律则护盾 ' + cv.shield, w / 2, 276);
      }} else {{
        ctx.fillStyle = 'rgba(148,163,184,0.22)';
        ctx.fillRect(70, 164, w - 140, 28);
        drawStyleToken(ctx, cv.waveX, 178, 20, '#e63946', 'trap');
        drawStyleToken(ctx, 470, 178, 24, '#52b788', 'good');
        ctx.fillStyle = stageInk;
        ctx.fillText('第 ' + cv.waveNum + ' 波防御 · 已部署单元 ' + cv.guards, w / 2, 276);
      }}
      ctx.restore();
    }}

    function renderAll() {{
      scoreEl.textContent = String(state.score);
      comboEl.textContent = String(state.combo);
      integrityEl.textContent = state.integrity + '/' + state.maxIntegrity;
      phaseEl.textContent = state.phase;
      feedbackBox.setAttribute('data-tone', state.tone);
      feedbackText.textContent = state.message;
      ablationEl.textContent = '正例 ' + state.normalHits + ' / 陷阱 ' + state.trapHits;
      drawChassisScene();
    }}

    function getSnapshot() {{
      return {{
        seed: state.seed,
        tick: state.tick,
        score: state.score,
        combo: state.combo,
        integrity: state.integrity,
        phase: state.phase,
        normalHits: state.normalHits,
        trapHits: state.trapHits,
        chassisId: CFG.chassisId,
        styleId: CFG.styleId,
        chassisVars: Object.assign({{}}, state.chassisVars),
      }};
    }}

    function ablationReport() {{
      return {{
        normalRuleVerified: state.normalHits > 0,
        misconceptionTrapVerified: state.trapHits > 0,
        normalHits: state.normalHits,
        trapHits: state.trapHits,
      }};
    }}

    document.getElementById('btn-rule').addEventListener('click', () => step(CFG.controls.ruleAction));
    document.getElementById('btn-alt').addEventListener('click', () => step(CFG.controls.altAction));
    document.getElementById('btn-trap').addEventListener('click', () => step(CFG.controls.trapAction));
    document.getElementById('btn-reset').addEventListener('click', () => reset(state.seed));
    soundBtn.addEventListener('click', () => {{
      audioOn = !audioOn;
      soundBtn.textContent = audioOn ? '音效：开' : '音效：关';
      soundBtn.setAttribute('aria-pressed', String(audioOn));
    }});
    canvas.addEventListener('click', () => step(CFG.controls.ruleAction));

    window.__CM__ = {{
      specVersion: '1.0',
      specialist: 'chatgame',
      chassisId: CFG.chassisId,
      styleId: CFG.styleId,
      topic: CFG.topic,
      misconceptionTrap: CFG.misconceptionTrap,
      legalActions,
      status: () => state.phase,
      state: getSnapshot,
      reset,
      step,
      ablationReport,
    }};

    reset(1);
  }})();
  </script>
</body>
</html>
"""
