"""Generate a zero-CDN, beginner-friendly Chinese HTML pinout and board-review card."""

from __future__ import annotations

import base64
import html
from pathlib import Path
from typing import Any


def _encode_image(path_str: str) -> str | None:
    p = Path(path_str).expanduser()
    if not p.is_file():
        return None
    suffix = p.suffix.lower().lstrip(".") or "png"
    mime = "image/jpeg" if suffix in {"jpg", "jpeg"} else f"image/{suffix}"
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def render_pinout_card(
    payload: dict[str, Any],
    output_path: Path,
    *,
    preview_images: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Render an offline Chinese HTML pinout & review card for non-EE founders and learners."""
    out = Path(output_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    project_name = str(payload.get("project_name") or "ChatPCB 硬件审板卡")
    summary = str(payload.get("summary") or "面向教学与创客打样的电路方案与接口说明卡。")
    board = payload.get("board") if isinstance(payload.get("board"), dict) else {}
    width_mm = float(board.get("width_mm", payload.get("width_mm", 60.0)))
    height_mm = float(board.get("height_mm", payload.get("height_mm", 50.0)))
    layers = int(board.get("layers", payload.get("layers", 2)))
    within_free = bool(board.get("within_jlc_free_100x100", width_mm <= 100.0 and height_mm <= 100.0))

    bom_summary = payload.get("bom_summary") if isinstance(payload.get("bom_summary"), dict) else {}
    parts_cost = bom_summary.get("parts_cost_per_board_cny_est", "待核算")
    feeder_fee = bom_summary.get("smt_extended_feeder_fee_cny_est", 0)
    basic_kinds = bom_summary.get("basic_kinds", 0)
    extended_kinds = bom_summary.get("extended_kinds", 0)

    interfaces = payload.get("interfaces")
    if not isinstance(interfaces, list) or not interfaces:
        pins = (payload.get("duino_handoff") or {}).get("pin_assignments") or payload.get("pins") or {}
        interfaces = [
            {
                "connector": str(name),
                "purpose": "自定义信号 / 功能引脚",
                "pins": str(pin),
                "voltage": "3.3V / 5V（核对电源轨）",
                "caution": "接线前确认共地，切勿反接电源",
            }
            for name, pin in pins.items()
        ]
        if not interfaces:
            for blk in payload.get("selected_blocks", []):
                interfaces.append({
                    "connector": str(blk.get("id", "BLK")),
                    "purpose": str(blk.get("name", "")),
                    "pins": "按标准积木接口定义",
                    "voltage": "按电路电源树",
                    "caution": (blk.get("rules") or ["接线前核对丝印"])[0],
                })

    gates = payload.get("evidence_gates") if isinstance(payload.get("evidence_gates"), dict) else {
        "spec_confirmed": "pending",
        "eda_ready": "not_required_for_l1",
        "sch_erc_passed": "pending",
        "pcb_drc_passed": "pending",
        "visual_checked": "pending",
        "physical_bringup": "unverified",
    }

    errors = payload.get("errors") or []
    warnings = payload.get("warnings") or []

    gate_labels = {
        "spec_confirmed": "1. 需求与引脚确认",
        "eda_ready": "2. EDA 软件就绪",
        "sch_erc_passed": "3. 原理图 ERC 零报错",
        "pcb_drc_passed": "4. PCB DRC 零报错",
        "visual_checked": "5. 实物预览图复核",
        "physical_bringup": "6. 实板上电点亮（必测）",
    }

    gate_pills = []
    for k, label in gate_labels.items():
        val = str(gates.get(k, "pending"))
        cls = "ok" if val in {"passed", "ready"} else ("warn" if val in {"not_required_for_l1", "pending"} else "danger")
        gate_pills.append(f'<div class="gate {cls}"><span>{html.escape(label)}</span><strong>{html.escape(val)}</strong></div>')

    iface_rows = []
    for item in interfaces:
        iface_rows.append(
            "<tr>"
            f"<td><strong>{html.escape(str(item.get('connector', '')))}</strong></td>"
            f"<td>{html.escape(str(item.get('purpose', '')))}</td>"
            f"<td><code>{html.escape(str(item.get('pins', '')))}</code></td>"
            f"<td>{html.escape(str(item.get('voltage', '')))}</td>"
            f"<td>{html.escape(str(item.get('caution', '')))}</td>"
            "</tr>"
        )

    bom_rows = []
    for item in (bom_summary.get("items") or []):
        lib = str(item.get("library_class", "Unknown"))
        badge_cls = "basic" if lib == "Basic" else "ext"
        bom_rows.append(
            "<tr>"
            f"<td><code>{html.escape(str(item.get('lcsc', '')))}</code></td>"
            f"<td>{html.escape(str(item.get('name', '')))}</td>"
            f"<td>{html.escape(str(item.get('footprint', '')))}</td>"
            f"<td><span class='pill {badge_cls}'>{html.escape(lib)}</span></td>"
            f"<td>{html.escape(str(item.get('qty_per_board', '')))}</td>"
            f"<td>{html.escape('；'.join(item.get('roles', [])))}</td>"
            "</tr>"
        )

    img_cards = []
    for img in (preview_images or []):
        src = _encode_image(str(img.get("path", "")))
        if src:
            caption = html.escape(str(img.get("caption") or Path(str(img["path"])).name))
            img_cards.append(f'<figure class="shot"><img src="{src}" alt="{caption}"/><figcaption>{caption}</figcaption></figure>')

    alerts_html = ""
    if errors or warnings:
        items_li = "".join(
            f"<li class='err'><strong>[阻断]</strong> {html.escape(str(e.get('message', e)))}</li>" for e in errors
        ) + "".join(
            f"<li class='wrn'><strong>[提醒]</strong> {html.escape(str(w.get('message', w)))}</li>" for w in warnings
        )
        alerts_html = f"<section class='card'><h2>待关注风险与排雷结果</h2><ul class='alerts'>{items_li}</ul></section>"

    free_badge = "10×10cm 内 · 符合免费券尺寸" if within_free else "超出 10×10cm · 可能产生常规板费"
    free_cls = "ok" if within_free else "warn"

    html_doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(project_name)} · 接口指示与审板卡</title>
<style>
  :root {{
    --bg: #f6f7f9; --card: #ffffff; --ink: #111827; --muted: #5b6472;
    --line: #e5e7eb; --accent: #0f62fe; --ok-bg: #e8f7ee; --ok-fg: #116b3b;
    --warn-bg: #fff5e6; --warn-fg: #9a5200; --bad-bg: #fdecec; --bad-fg: #a61b1b;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; background: var(--bg); color: var(--ink); line-height: 1.55; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: 24px 18px 48px; }}
  .hero {{ background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 22px 24px; margin-bottom: 16px; }}
  .hero h1 {{ margin: 0 0 6px; font-size: 24px; }}
  .hero p {{ margin: 0 0 14px; color: var(--muted); }}
  .meta {{ display: flex; flex-wrap: wrap; gap: 10px; }}
  .pill {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 13px; font-weight: 600; background: #eef2ff; color: #1e40af; }}
  .pill.ok, .pill.basic {{ background: var(--ok-bg); color: var(--ok-fg); }}
  .pill.warn, .pill.ext {{ background: var(--warn-bg); color: var(--warn-fg); }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; margin-bottom: 16px; }}
  h2 {{ margin: 0 0 12px; font-size: 17px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }}
  th {{ color: var(--muted); font-weight: 600; font-size: 13px; }}
  code {{ background: #f1f5f9; padding: 2px 6px; border-radius: 6px; font-size: 13px; }}
  .gates {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; }}
  .gate {{ border-radius: 10px; padding: 10px 12px; border: 1px solid var(--line); display: flex; flex-direction: column; gap: 4px; font-size: 13px; }}
  .gate.ok {{ background: var(--ok-bg); color: var(--ok-fg); }}
  .gate.warn {{ background: var(--warn-bg); color: var(--warn-fg); }}
  .gate.danger {{ background: var(--bad-bg); color: var(--bad-fg); }}
  .shots {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
  .shot {{ margin: 0; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: #fafafa; }}
  .shot img {{ width: 100%; height: auto; display: block; }}
  .shot figcaption {{ padding: 8px 10px; font-size: 13px; color: var(--muted); }}
  .alerts {{ margin: 0; padding-left: 18px; }}
  .alerts li.err {{ color: var(--bad-fg); margin-bottom: 6px; }}
  .alerts li.wrn {{ color: var(--warn-fg); margin-bottom: 6px; }}
  .checklist {{ margin: 0; padding-left: 20px; }}
  .checklist li {{ margin-bottom: 6px; }}
  @media print {{ body {{ background: #fff; }} .wrap {{ padding: 0; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <h1>{html.escape(project_name)} · 接口指示与审板卡</h1>
    <p>{html.escape(summary)}</p>
    <div class="meta">
      <span class="pill">尺寸 {width_mm:g} × {height_mm:g} mm · {layers} 层板</span>
      <span class="pill {free_cls}">{free_badge}</span>
      <span class="pill">基础库 {basic_kinds} 种 · 扩展库 {extended_kinds} 种</span>
      <span class="pill">单板元件估算约 ¥{html.escape(str(parts_cost))} · SMT 扩展库换料费估算约 ¥{html.escape(str(feeder_fee))}</span>
    </div>
  </header>

  {alerts_html}

  {"<section class='card'><h2>视觉预览图</h2><div class='shots'>" + "".join(img_cards) + "</div></section>" if img_cards else ""}

  <section class="card">
    <h2>接口怎么接（给大卫与固件开发看的人话引脚表）</h2>
    <table>
      <thead><tr><th>接口/标号</th><th>干什么用</th><th>引脚/丝印顺序</th><th>工作电压</th><th>防踩坑提醒</th></tr></thead>
      <tbody>{"".join(iface_rows) or "<tr><td colspan='5'>暂未提供接口清单</td></tr>"}</tbody>
    </table>
  </section>

  {"<section class='card'><h2>物料与成本拆解（参考估算，实际以立创下单页为准）</h2><table><thead><tr><th>立创编号</th><th>型号</th><th>封装</th><th>库别</th><th>单板数量</th><th>用途</th></tr></thead><tbody>" + "".join(bom_rows) + "</tbody></table></section>" if bom_rows else ""}

  <section class="card">
    <h2>独立证据门（每一步状态严格分开）</h2>
    <div class="gates">{"".join(gate_pills)}</div>
  </section>

  <section class="card">
    <h2>送去打板前，你只需要确认这 3 件事</h2>
    <ol class="checklist">
      <li><strong>接口朝向与固定孔</strong>：上面的尺寸和接口朝向是否能装进你的结构/外壳？</li>
      <li><strong>焊接方式与换料费</strong>：如果走嘉立创 SMT，扩展库换料费（约 ¥15/种）是否可接受，还是把排针/接插件改成手焊？</li>
      <li><strong>余额与免费券</strong>：嘉立创客户端不开放账户余额读取；打开官方下单页后，请亲眼确认免费券和应付金额再点支付。</li>
    </ol>
  </section>
</div>
</body>
</html>
"""
    out.write_text(html_doc, encoding="utf-8")
    return {
        "success": True,
        "output_path": str(out),
        "project_name": project_name,
        "interface_count": len(interfaces),
        "embedded_image_count": len(img_cards),
    }
