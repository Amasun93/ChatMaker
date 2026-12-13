from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker import route  # noqa: E402
from chatmaker.cad import generator as cad_generator  # noqa: E402
from chatmaker.cad import openscad_runtime  # noqa: E402
from chatmaker.installers import downloads  # noqa: E402
from chatmaker.web import audit as web_audit  # noqa: E402
from chatmaker.web import generator as web_generator  # noqa: E402
from chatmaker.web import planner as web_planner  # noqa: E402
from chatmaker.web import playground as web_playground  # noqa: E402


class P0P1UpgradesTests(unittest.TestCase):
    def test_cli_entrypoints_support_utf8_bom_request_file_and_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            route_file = root / "route_bom.json"
            route_file.write_text(json.dumps({"pcb": {"goal": "Shield"}}), encoding="utf-8-sig")
            self.assertEqual(route.main(["--request-file", str(route_file)]), 0)

            brief_file = root / "brief.json"
            brief_file.write_text(
                json.dumps(
                    {
                        "kind": "classroom-tool",
                        "idea": "课堂声音提醒",
                        "audience_scene": "小学科学课",
                        "desired_feeling": "清晰直觉",
                        "primary_action": "切换阈值",
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8-sig",
            )
            self.assertEqual(web_planner.main(["--brief-file", str(brief_file)]), 0)

            out_html = root / "page.html"
            web_req = {
                "kind": "classroom-tool",
                "title": "课堂声音提醒",
                "prompt": "切换阈值",
                "primary_label": "触发提醒",
                "direction_id": "auto",
            }
            with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(web_req, ensure_ascii=False))):
                self.assertEqual(
                    web_generator.main(["--request-json", "-", "--output", str(out_html)]),
                    0,
                )
            self.assertTrue(out_html.is_file())

    def test_openscad_runtime_aligns_with_runtime_sources_registry(self):
        registry = downloads.load_runtime_sources()
        openscad_entry = registry["desktop_tools"]["openscad"]
        self.assertEqual(openscad_runtime.WINGET_PACKAGE_ID, openscad_entry["winget_package_id"])
        self.assertEqual(openscad_runtime.OFFICIAL_DOWNLOAD_URL, openscad_entry["sources"][0]["url"])

    def test_web_audit_catches_js_syntax_craft_anti_patterns_and_hardware_honesty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad_js = root / "bad_js.html"
            bad_js.write_text(
                "<!doctype html><html lang='zh-CN'><head><meta name='viewport' content='width=device-width'>"
                "<style>a{transition:all .2s;transform:scale(0);}</style></head>"
                "<body><output id='n'>0</output><script>const x = ;</script></body></html>",
                encoding="utf-8",
            )
            bad_res = web_audit.audit_html_file(
                bad_js,
                kind="hardware-interface",
                which=lambda _: "node",
                runner=lambda cmd, **kwargs: subprocess.CompletedProcess(cmd, 1, "", "SyntaxError: Unexpected token ';'"),
            )
            self.assertFalse(bad_res["success"])
            err_codes = {e["code"] for e in bad_res["errors"]}
            self.assertIn("INLINE_JS_SYNTAX_ERROR", err_codes)
            self.assertIn("MISSING_SIMULATION_LABEL", err_codes)
            self.assertIn("MISSING_DISCONNECTED_STATE", err_codes)
            warn_codes = {w["code"] for w in bad_res["warnings"]}
            self.assertIn("TRANSITION_ALL_FORBIDDEN", warn_codes)
            self.assertIn("SCALE_ZERO_ENTRY", warn_codes)
            self.assertIn("MISSING_REDUCED_MOTION", warn_codes)
            self.assertIn("MISSING_TABULAR_NUMS", warn_codes)

    def test_upgraded_playground_includes_craft_lab_and_passes_web_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "playground.html"
            res = web_playground.generate_playground(
                web_playground.PlaygroundRequest(
                    kind="hardware-interface",
                    title="Craft Lab 测试",
                    brief="验证 6 套基因与 4 个微交互原语",
                    advanced=True,
                ),
                out,
            )
            self.assertTrue(out.is_file())
            text = out.read_text(encoding="utf-8")
            for dna in ("apple", "linear", "raycast", "stripe", "airbnb", "oura"):
                self.assertIn(f'data-dna="{dna}"', text)
            self.assertIn('id="craft-switch"', text)
            self.assertIn('id="craft-hold"', text)
            self.assertIn('id="craft-flip"', text)
            self.assertIn('id="selection-status"', text)
            self.assertIn("模拟", text)
            audit = web_audit.audit_html_file(out, kind="hardware-interface")
            self.assertTrue(audit["success"], audit["errors"])
            self.assertEqual(audit["warnings"], [], audit["warnings"])
            self.assertEqual(res.evidence["browser_interaction"], "unverified")

    def test_chatcad_consumes_chatpcb_handoff_with_rounded_corners_and_lip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            handoff_path = root / "gate0_plan.json"
            handoff_path.write_text(
                json.dumps(
                    {
                        "project_name": "Custom_Shield_V1",
                        "cad_handoff": {
                            "board_width_mm": 65.0,
                            "board_height_mm": 50.0,
                            "mounting_holes": [
                                {"x": 4.0, "y": 4.0, "diameter_mm": 3.2},
                                {"x": 61.0, "y": 4.0, "diameter_mm": 3.2},
                                {"x": 61.0, "y": 46.0, "diameter_mm": 3.2},
                                {"x": 4.0, "y": 46.0, "diameter_mm": 3.2},
                            ],
                            "edge_connectors": [{"id": "BLK-PWR-USBC6", "recommended_edge": "left"}],
                        },
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8-sig",
            )
            out_dir = root / "enclosure"
            res = cad_generator.execute_request(
                {
                    "action": "generate",
                    "mode": "chat3d",
                    "project_name": "Shield_Enclosure",
                    "pcb_handoff_file": str(handoff_path),
                    "output_dir": str(out_dir),
                    "parameters": {"corner_radius": 3.5, "lid_lip": 2.0},
                }
            )
            self.assertTrue(res["success"], res)
            scad = (out_dir / "Shield_Enclosure.scad").read_text(encoding="utf-8")
            self.assertIn("corner_radius = 3.5;", scad)
            self.assertIn("lid_lip = 2.0;", scad)
            self.assertIn("[-28.5,-21.0]", scad)
            self.assertIn("[28.5,21.0]", scad)
            self.assertEqual(res["side_openings"][0]["face"], "left")


if __name__ == "__main__":
    unittest.main()
