"""T0 offline procedural style packs (Look Contract) & sprite-sheet recipe constants.

Each style pack implements distinct procedural Canvas background/surface/particle
painters plus WebAudio timbre parameters—forbidding color-only theme swaps.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StylePack:
    id: str
    name: str
    mood: str
    vars_css: str
    painter_js: str
    audio_waveform: str
    audio_base_hz: int


_STYLE_PACKS: tuple[StylePack, ...] = (
    StylePack(
        id="cozy-pixel",
        name="温暖像素工坊",
        mood="经典掌机像素网格、视差地平线与铆钉工坊面板",
        vars_css=(
            "--cg-bg:#1a2130;--cg-surface:#252f44;--cg-ink:#f6f1de;--cg-muted:#b5c0d4;"
            "--cg-accent:#ffb703;--cg-good:#52b788;--cg-bad:#e63946;--cg-border:#445472;"
            "--cg-radius:10px;--cg-shadow:0 8px 0 #0f141e;"
        ),
        painter_js="""
function drawStyleBackdrop(ctx, w, h, tick) {
  ctx.fillStyle = '#151c28';
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = '#202b3d';
  for (let x = 0; x < w; x += 24) {
    for (let y = 0; y < h; y += 24) {
      if (((x + y) / 24) % 2 === 0) ctx.fillRect(x, y, 2, 2);
    }
  }
  const horizon = Math.round(h * 0.78);
  ctx.fillStyle = '#1d2738';
  ctx.fillRect(0, horizon, w, h - horizon);
  ctx.fillStyle = '#33435e';
  for (let x = (-(tick * 12) % 48); x < w; x += 48) {
    ctx.fillRect(x, horizon + 6, 20, 4);
  }
  ctx.strokeStyle = '#445472';
  ctx.lineWidth = 4;
  ctx.strokeRect(6, 6, w - 12, h - 12);
  ctx.fillStyle = '#ffb703';
  for (const [rx, ry] of [[14, 14], [w - 20, 14], [14, h - 20], [w - 20, h - 20]]) {
    ctx.fillRect(rx, ry, 6, 6);
  }
}
function drawStyleToken(ctx, x, y, r, color, shape) {
  const px = Math.round(x - r), py = Math.round(y - r), size = Math.round(r * 2);
  ctx.fillStyle = '#0f141e';
  ctx.fillRect(px + 3, py + 4, size, size);
  ctx.fillStyle = color;
  ctx.fillRect(px, py, size, size);
  ctx.fillStyle = 'rgba(255,255,255,0.28)';
  ctx.fillRect(px + 3, py + 3, size - 6, 4);
  if (shape === 'trap') {
    ctx.fillStyle = '#fff3f0';
    ctx.fillRect(x - 6, y - 2, 12, 4);
  }
}
""",
        audio_waveform="square",
        audio_base_hz=440,
    ),
    StylePack(
        id="ink-notebook",
        name="墨水课堂手账",
        mood="棉纸格纹笔记本、手绘墨线边框与印章式批注反馈",
        vars_css=(
            "--cg-bg:#f7f1e3;--cg-surface:#fffdf8;--cg-ink:#1f2a24;--cg-muted:#5a655e;"
            "--cg-accent:#c84b31;--cg-good:#2d6a4f;--cg-bad:#b22222;--cg-border:#2b3a32;"
            "--cg-radius:14px;--cg-shadow:6px 6px 0 #2b3a32;"
        ),
        painter_js="""
function drawStyleBackdrop(ctx, w, h) {
  ctx.fillStyle = '#fffaf0';
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = 'rgba(43, 58, 50, 0.11)';
  ctx.lineWidth = 1;
  for (let x = 24; x < w; x += 24) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
  }
  for (let y = 24; y < h; y += 24) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(200, 75, 49, 0.35)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(46, 0); ctx.lineTo(46, h); ctx.stroke();
  ctx.strokeStyle = '#2b3a32';
  ctx.strokeRect(8, 8, w - 16, h - 16);
}
function drawStyleToken(ctx, x, y, r, color, shape) {
  ctx.save();
  ctx.fillStyle = '#fffdf8';
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.setLineDash([4, 3]);
  ctx.beginPath();
  ctx.arc(x, y, Math.max(4, r - 5), 0, Math.PI * 2);
  ctx.stroke();
  if (shape === 'trap') {
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(x - 6, y - 6); ctx.lineTo(x + 6, y + 6);
    ctx.moveTo(x + 6, y - 6); ctx.lineTo(x - 6, y + 6);
    ctx.stroke();
  }
  ctx.restore();
}
""",
        audio_waveform="triangle",
        audio_base_hz=520,
    ),
    StylePack(
        id="neon-lab",
        name="精密霓虹实验舱",
        mood="示波器扫描暗场、发丝金属框线与高对比仪表灯光",
        vars_css=(
            "--cg-bg:#080c14;--cg-surface:#101826;--cg-ink:#ebf5ff;--cg-muted:#8da3bd;"
            "--cg-accent:#38e4c7;--cg-good:#4ade80;--cg-bad:#fb7185;--cg-border:#25364d;"
            "--cg-radius:16px;--cg-shadow:0 18px 40px rgba(0,0,0,0.55);"
        ),
        painter_js="""
function drawStyleBackdrop(ctx, w, h, tick) {
  ctx.fillStyle = '#09101a';
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = 'rgba(56, 228, 199, 0.1)';
  ctx.lineWidth = 1;
  for (let x = 0; x < w; x += 32) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
  }
  for (let y = 0; y < h; y += 32) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
  }
  const scanY = (tick * 40) % h;
  ctx.fillStyle = 'rgba(56, 228, 199, 0.06)';
  ctx.fillRect(0, scanY, w, 18);
  ctx.strokeStyle = '#25364d';
  ctx.lineWidth = 2;
  ctx.strokeRect(4, 4, w - 8, h - 8);
}
function drawStyleToken(ctx, x, y, r, color, shape) {
  ctx.save();
  ctx.fillStyle = color;
  ctx.shadowColor = color;
  ctx.shadowBlur = 12;
  ctx.beginPath();
  if (shape === 'trap') {
    ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath();
  } else {
    ctx.arc(x, y, r, 0, Math.PI * 2);
  }
  ctx.fill();
  ctx.restore();
}
""",
        audio_waveform="sine",
        audio_base_hz=660,
    ),
    StylePack(
        id="clay-board",
        name="立体黏土教具桌",
        mood="柔光暖调立体积木教具、饱满高光圆角与温润反馈",
        vars_css=(
            "--cg-bg:#eef5ef;--cg-surface:#ffffff;--cg-ink:#1c2d27;--cg-muted:#556e65;"
            "--cg-accent:#f46036;--cg-good:#2a9d8f;--cg-bad:#d62828;--cg-border:#c9ded5;"
            "--cg-radius:24px;--cg-shadow:0 12px 0 #c5d9d0;"
        ),
        painter_js="""
function drawStyleBackdrop(ctx, w, h) {
  ctx.fillStyle = '#e8f2ec';
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = '#d5e7de';
  ctx.beginPath(); ctx.arc(w * 0.16, h * 0.22, 62, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.arc(w * 0.84, h * 0.78, 76, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 6;
  ctx.strokeRect(10, 10, w - 20, h - 20);
}
function drawStyleToken(ctx, x, y, r, color, shape) {
  ctx.save();
  ctx.fillStyle = 'rgba(28, 45, 39, 0.14)';
  ctx.beginPath(); ctx.arc(x + 2, y + 5, r, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = color;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.45)';
  ctx.beginPath(); ctx.ellipse(x - r * 0.28, y - r * 0.32, r * 0.35, r * 0.2, -0.5, 0, Math.PI * 2); ctx.fill();
  if (shape === 'trap') {
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(x - 5, y); ctx.lineTo(x + 5, y); ctx.stroke();
  }
  ctx.restore();
}
""",
        audio_waveform="sine",
        audio_base_hz=480,
    ),
)

_BY_ID = {pack.id: pack for pack in _STYLE_PACKS}


def list_style_packs() -> tuple[StylePack, ...]:
    return _STYLE_PACKS


def get_style_pack(style_id: str) -> StylePack:
    if style_id not in _BY_ID:
        raise ValueError(f"unknown ChatGame style pack: {style_id!r}")
    return _BY_ID[style_id]
