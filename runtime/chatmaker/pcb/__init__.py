"""ChatPCB runtime package for zero-install planning, independent fab audits, and safe order preflight."""

from __future__ import annotations

from .audit_bom_cpl import audit_bom_cpl
from .audit_gerber import audit_gerber
from .blocks import LCSC_PARTS_CATALOG, VERIFIED_BLOCKS, list_blocks, plan_board
from .eda_runtime import copilot_status, eda_status, order_preflight
from .pinout_card import render_pinout_card

__all__ = [
    "LCSC_PARTS_CATALOG",
    "VERIFIED_BLOCKS",
    "audit_bom_cpl",
    "audit_gerber",
    "copilot_status",
    "eda_status",
    "list_blocks",
    "order_preflight",
    "plan_board",
    "render_pinout_card",
]
