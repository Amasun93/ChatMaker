from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "runtime") not in sys.path:
    sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.web.audit import audit_html_file  # noqa: E402
from chatmaker.web.craft_kit import list_dnas, list_primitives, render_craft_bundle  # noqa: E402
from chatmaker.web.generator import WebProjectRequest, generate_single_file  # noqa: E402


class CraftKitAndAuditTests(unittest.TestCase):
    def test_craft_kit_covers_all_six_dnas_and_primitives(self):
        dnas = list_dnas()
        prims = list_primitives()
        self.assertEqual({d.id for d in dnas}, {"apple", "linear", "raycast", "stripe", "airbnb", "oura"})
        self.assertTrue({"squish-switch", "rubber-segment", "hold-button", "slide-commit", "flip-card", "split-flap", "spotlight-card"}.issubset(set(prims)))

        for dna in dnas:
            css_txt, js_txt = render_craft_bundle(dna=dna.id, primitives=prims)
            self.assertIn(dna.css_vars[:12], css_txt)
            self.assertIn("tabular-nums", css_txt)
            self.assertIn("craft:holdcomplete", js_txt)
            self.assertIn("craft:commit", js_txt)

    def test_chatweb_classroom_and_hardware_pages_pass_craft_audit_with_zero_warnings(self):
        cases = (
            ("classroom-tool", "editorial-signal"),
            ("classroom-tool", "tactile-spark"),
            ("classroom-tool", "quiet-focus"),
            ("hardware-interface", "device-console"),
            ("hardware-interface", "tactile-control"),
            ("hardware-interface", "field-monitor"),
        )
        with tempfile.TemporaryDirectory() as directory:
            for idx, (kind, direction_id) in enumerate(cases):
                out = Path(directory) / f"page_{idx}.html"
                generate_single_file(
                    WebProjectRequest(
                        kind=kind,
                        title=f"工艺样本 {idx}",
                        prompt="验证无外部依赖、无告警交互工艺。",
                        primary_label="开始触发",
                        direction_id=direction_id,
                    ),
                    out,
                )
                audit = audit_html_file(out, kind=kind)
                self.assertTrue(audit["success"], audit)
                self.assertEqual(audit["errors"], [], f"{direction_id} errors: {audit['errors']}")
                self.assertEqual(audit["warnings"], [], f"{direction_id} warnings: {audit['warnings']}")


if __name__ == "__main__":
    unittest.main()
