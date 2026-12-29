from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.installers import downloads  # noqa: E402
from chatmaker.pcb import audit_bom_cpl, audit_gerber, copilot_status, eda_status, list_blocks, order_preflight, plan_board, render_pinout_card  # noqa: E402
from chatmaker.pcb import eda_runtime  # noqa: E402
from chatmaker.pcb.cli import execute_request  # noqa: E402
from chatmaker.route import execute_request as route_execute  # noqa: E402


def _make_gerber_pack(
    folder: Path,
    *,
    width_mm: float = 40.0,
    height_mm: float = 25.0,
    closed_outline: bool = True,
    drill_points: list[tuple[float, float]] | None = None,
    include_bottom_mask: bool = True,
) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    x_max = int(round(width_mm * 10000))
    y_max = int(round(height_mm * 10000))
    outline_lines = [
        "%MOMM*%",
        "%FSLAX44Y44*%",
        "G04 Board Outline*",
        "X0Y0D02*",
        f"X{x_max}Y0D01*",
        f"X{x_max}Y{y_max}D01*",
        f"X0Y{y_max}D01*",
    ]
    if closed_outline:
        outline_lines.append("X0Y0D01*")
    outline_lines.append("M02*")
    (folder / "Board_Outline.GKO").write_text("\n".join(outline_lines) + "\n", encoding="utf-8")
    (folder / "Top.GTL").write_text("%MOMM*%\n%FSLAX44Y44*%\nM02*\n", encoding="utf-8")
    (folder / "Bottom.GBL").write_text("%MOMM*%\n%FSLAX44Y44*%\nM02*\n", encoding="utf-8")
    (folder / "TopMask.GTS").write_text("%MOMM*%\n%FSLAX44Y44*%\nM02*\n", encoding="utf-8")
    if include_bottom_mask:
        (folder / "BottomMask.GBS").write_text("%MOMM*%\n%FSLAX44Y44*%\nM02*\n", encoding="utf-8")

    points = drill_points if drill_points is not None else [(4.0, 4.0), (width_mm - 4.0, height_mm - 4.0)]
    drl_lines = ["M48", "METRIC,TZ", "T1C1.000", "%", "T1"]
    for px, py in points:
        drl_lines.append(f"X{px:.3f}Y{py:.3f}")
    drl_lines.append("M30")
    (folder / "Drill.DRL").write_text("\n".join(drl_lines) + "\n", encoding="utf-8")


class ChatPCBTests(unittest.TestCase):
    def test_list_blocks_and_plan_board_happy_path(self):
        blocks = list_blocks()
        self.assertTrue(blocks["success"])
        self.assertGreaterEqual(blocks["block_count"], 10)

        plan = plan_board(
            {
                "project_name": "CyberFish_Mainboard_V1",
                "width_mm": 65,
                "height_mm": 55,
                "layers": 4,
                "mcu": "esp32-s3",
                "blocks": ["BLK-PWR-USBC16", "BLK-PWR-LDO33", "BLK-MCU-ESP32S3", "BLK-IO-I2C", "BLK-IO-SERVO", "BLK-MECH-HOLES"],
                "pins": {"I2C_SDA": "GPIO8", "I2C_SCL": "GPIO9", "SERVO_1": "GPIO4"},
            }
        )
        self.assertTrue(plan["success"], plan["errors"])
        self.assertTrue(plan["board"]["within_jlc_free_100x100"])
        self.assertEqual(plan["evidence_gates"]["physical_bringup"], "unverified")
        self.assertEqual(len(plan["cad_handoff"]["mounting_holes"]), 4)

    def test_plan_board_catches_servo_on_3v3_forbidden_gpio_and_duplicate_pin(self):
        bad = plan_board(
            {
                "project_name": "Broken_Board",
                "width_mm": 120,
                "height_mm": 80,
                "layers": 2,
                "mcu": "esp32-s3",
                "blocks": ["BLK-PWR-LDO33", "BLK-MCU-ESP32S3", "BLK-IO-SERVO"],
                "power_rails": {"BLK-IO-SERVO": "3.3V"},
                "pins": {"SERVO": "GPIO28", "LED": "GPIO28"},
            }
        )
        self.assertFalse(bad["success"])
        codes = {e["code"] for e in bad["errors"]}
        self.assertIn("SERVO_ON_3V3_RAIL", codes)
        self.assertIn("ESP32_S3_FORBIDDEN_GPIO", codes)
        self.assertIn("DUPLICATE_PIN_ASSIGNMENT", codes)
        warn_codes = {w["code"] for w in bad["warnings"]}
        self.assertIn("EXCEEDS_FREE_SIZE", warn_codes)
        self.assertIn("NO_MOUNTING_HOLES", warn_codes)

    def test_eda_status_detects_missing_and_valid_binary_without_hardcoding(self):
        missing = eda_status(platform_name="win32", environ={}, which=lambda _: None)
        self.assertTrue(missing["success"])
        self.assertFalse(missing["installed"])
        self.assertFalse(missing["ready"])
        self.assertIn("嘉立创 EDA 专业版", missing["user_prompt"])
        self.assertIn("半离线", missing["user_prompt"])
        self.assertIn("免登录", missing["user_prompt"])
        guide = missing["install_guide"]
        self.assertEqual(guide["source_registry_key"], "desktop_tools.lceda_pro")
        self.assertEqual(guide["recommended_mode"], "HALF_OFFLINE")
        self.assertFalse(guide["login_required_for_design"])
        self.assertTrue(guide["login_required_for_order"])
        self.assertGreaterEqual(len(guide["steps"]), 3)

    def test_eda_runtime_loads_maintained_download_sources_from_registry(self):
        registry = downloads.load_runtime_sources()
        lceda_entry = registry["desktop_tools"]["lceda_pro"]
        source_urls = {row["region"]: row["url"] for row in lceda_entry["sources"]}
        self.assertEqual(eda_runtime.JLC_DOWNLOAD_URL, source_urls["mainland"])
        self.assertEqual(eda_runtime.EASYEDA_DOWNLOAD_URL, source_urls["international"])
        self.assertEqual(
            ".".join(str(part) for part in eda_runtime.MIN_SUPPORTED_VERSION),
            lceda_entry["min_supported_version"],
        )
        self.assertFalse(lceda_entry["login_required_for_design"])
        self.assertEqual(lceda_entry["recommended_mode"], "HALF_OFFLINE")

        with tempfile.TemporaryDirectory() as tmp:
            fake_exe = Path(tmp) / "lceda-pro.exe"
            fake_exe.write_text("", encoding="utf-8")

            def fake_runner(cmd, **kwargs):
                if "--help" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "JLCEDA Pro 4.1.128\n", "")
                if cmd[-2:] == ["mode", "query"]:
                    return subprocess.CompletedProcess(cmd, 0, '{"ok":true,"value":{"mode":"HALF_OFFLINE"}}', "")
                return subprocess.CompletedProcess(cmd, 1, "", "")

            ready = eda_status(
                platform_name="win32",
                environ={"LCEDA_PRO_BINARY": str(fake_exe)},
                which=lambda _: None,
                runner=fake_runner,
            )
            self.assertTrue(ready["installed"])
            self.assertTrue(ready["ready"])
            self.assertEqual(ready["version"], "4.1.128")
            self.assertEqual(ready["run_mode"], "HALF_OFFLINE")

    def test_copilot_status_supports_unconfigured_and_config_file(self):
        empty = copilot_status(environ={}, which=lambda _: None)
        self.assertTrue(empty["success"])
        self.assertFalse(empty["configured"])
        self.assertEqual(empty["recommended_setup"]["env_var"], "CHATMAKER_PCB_COPILOT_CMD")

        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "copilot.json"
            cfg.write_text('{"engine_name":"codex-pcb","command":["python","run.py"]}', encoding="utf-8")
            active = copilot_status(environ={"CHATMAKER_PCB_COPILOT_CONFIG": str(cfg)}, which=lambda _: None)
            self.assertTrue(active["configured"])
            self.assertEqual(active["mode"], "config_file")
            self.assertEqual(active["details"]["engine_name"], "codex-pcb")

    def test_audit_gerber_good_and_faulty_packs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            good_dir = root / "good"
            _make_gerber_pack(good_dir, width_mm=40.0, height_mm=25.0, closed_outline=True)
            res = audit_gerber(good_dir)
            self.assertTrue(res["success"], res["errors"])
            self.assertEqual(res["board_size_mm"], {"width_mm": 40.0, "height_mm": 25.0})
            self.assertTrue(res["outline_closed"])
            self.assertTrue(res["within_jlc_free_100x100"])
            self.assertEqual(res["drill_hole_count"], 2)

            zip_path = root / "good.zip"
            with zipfile.ZipFile(zip_path, "w") as zf:
                for p in good_dir.iterdir():
                    zf.write(p, arcname=p.name)
            zip_res = audit_gerber(zip_path)
            self.assertTrue(zip_res["success"], zip_res["errors"])

            bad_dir = root / "bad"
            _make_gerber_pack(
                bad_dir,
                width_mm=105.0,
                height_mm=50.0,
                closed_outline=False,
                drill_points=[(120.0, 20.0)],
            )
            bad_res = audit_gerber(bad_dir)
            self.assertFalse(bad_res["success"])
            bad_codes = {e["code"] for e in bad_res["errors"]}
            self.assertIn("OPEN_OUTLINE", bad_codes)
            self.assertIn("DRILL_OUT_OF_BOARD", bad_codes)
            self.assertIn("EXCEEDS_FREE_SIZE", {w["code"] for w in bad_res["warnings"]})

    def test_audit_bom_cpl_good_and_faulty_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bom = root / "bom.csv"
            cpl = root / "cpl.csv"
            bom.write_text(
                "Designator,Comment,Footprint,LCSC Part #,Library Type\n"
                "U1,AMS1117-3.3,SOT-223,C6186,Basic\n"
                "R1,5.1k,R0603,C23186,Basic\n"
                "J1,TYPE-C-6P,TYPE-C-SMD,C456012,Extended\n",
                encoding="utf-8",
            )
            cpl.write_text(
                "Designator,Mid X,Mid Y,Layer,Rotation\n"
                "U1,15mm,12mm,TopLayer,0\n"
                "R1,22mm,12mm,TopLayer,90\n"
                "J1,5mm,12mm,TopLayer,180\n",
                encoding="utf-8",
            )
            ok = audit_bom_cpl(bom, cpl, board_bbox_mm={"min_x": 0.0, "max_x": 40.0, "min_y": 0.0, "max_y": 25.0})
            self.assertTrue(ok["success"], ok["errors"])
            self.assertEqual(ok["library_breakdown"]["basic_kinds"], 2)
            self.assertEqual(ok["library_breakdown"]["extended_kinds"], 1)
            self.assertEqual(ok["library_breakdown"]["estimated_smt_feeder_fee_cny"], 15.0)

            bad_bom = root / "bad_bom.csv"
            bad_cpl = root / "bad_cpl.csv"
            bad_bom.write_text(
                "Designator,Comment,Footprint,LCSC Part #\n"
                "U1,MCU,QFN-48,C999999\n"
                "R1,10k,R0603,C25804\n",
                encoding="utf-8",
            )
            bad_cpl.write_text(
                "Designator,Mid X,Mid Y,Layer,Rotation\n"
                "U1,85mm,12mm,TopLayer,0\n",
                encoding="utf-8",
            )
            bad = audit_bom_cpl(
                bad_bom,
                bad_cpl,
                board_bbox_mm={"min_x": 0.0, "max_x": 40.0, "min_y": 0.0, "max_y": 25.0},
                hand_solder=True,
            )
            self.assertFalse(bad["success"])
            bad_codes = {e["code"] for e in bad["errors"]}
            self.assertIn("MISSING_IN_CPL", bad_codes)
            self.assertIn("CPL_OUT_OF_BOARD", bad_codes)
            self.assertIn("HAND_SOLDER_HARD_PACKAGE", {w["code"] for w in bad["warnings"]})

    def test_order_preflight_enforces_four_gates_and_balance_notice(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gb = root / "gerber"
            _make_gerber_pack(gb, width_mm=40.0, height_mm=25.0)
            bom = root / "bom.csv"
            cpl = root / "cpl.csv"
            bom.write_text("Designator,Comment,Footprint,LCSC Part #\nU1,AMS1117-3.3,SOT-223,C6186\n", encoding="utf-8")
            cpl.write_text("Designator,Mid X,Mid Y,Layer,Rotation\nU1,15,12,TopLayer,0\n", encoding="utf-8")

            eda_ready = {"installed": True, "ready": True, "version": "4.1.128", "run_mode": "HALF_OFFLINE"}
            blocked = order_preflight(
                {"gerber_path": str(gb), "bom_path": str(bom), "cpl_path": str(cpl), "order_confirmed": False},
                eda_probe=eda_ready,
            )
            self.assertFalse(blocked["ready_to_open_order_page"])
            self.assertFalse(blocked["step_3_cost_and_balance"]["balance_checked"])
            self.assertIn("不开放账户余额", blocked["step_3_cost_and_balance"]["balance_notice"])
            blocker_steps = {b["step"] for b in blocked["blockers"]}
            self.assertIn("2_eda_login_and_mode", blocker_steps)
            self.assertIn("4_user_authorization", blocker_steps)

            ready = order_preflight(
                {
                    "gerber_path": str(gb),
                    "bom_path": str(bom),
                    "cpl_path": str(cpl),
                    "user_info": {"username": "tester", "customerCode": "123456A"},
                    "order_confirmed": True,
                },
                eda_probe=eda_ready,
            )
            self.assertTrue(ready["ready_to_open_order_page"], ready["blockers"])
            self.assertEqual(ready["status"], "ready_to_open_order_page")
            self.assertFalse(ready["step_4_authorization"]["auto_pay_supported"])

    def test_render_pinout_card_and_route_integration(self):
        plan = execute_request(
            {
                "action": "plan-board",
                "project_name": "Classroom_Demo",
                "width_mm": 60,
                "height_mm": 40,
                "blocks": ["BLK-PWR-USBC6", "BLK-MCU-SOCKET", "BLK-IO-I2C", "BLK-MECH-HOLES"],
                "pins": {"I2C_SDA": "A4", "I2C_SCL": "A5"},
            }
        )
        with tempfile.TemporaryDirectory() as tmp:
            html_out = Path(tmp) / "review_card.html"
            res = render_pinout_card(plan, html_out)
            self.assertTrue(res["success"])
            content = html_out.read_text(encoding="utf-8")
            self.assertIn("Classroom_Demo", content)
            self.assertIn("A4", content)
            self.assertNotIn("https://", content)

        routed = route_execute({"pcb": {"goal": "Turn breadboard into 2-layer shield"}})
        self.assertTrue(routed["success"])
        self.assertEqual(routed["route"], "pcb")
        self.assertEqual(routed["specialists"], ["chatpcb"])

        combined = route_execute(
            {
                "hardware": {"board": "esp32-devkit-v1"},
                "pcb": {"goal": "Custom carrier board"},
            }
        )
        self.assertTrue(combined["success"])
        self.assertEqual(combined["route"], "combined")
        self.assertEqual(combined["specialists"], ["chatduino", "chatpcb"])

    def test_audit_gerber_copper_connectivity_and_isolated_segment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "conn"
            _make_gerber_pack(root, width_mm=40.0, height_mm=25.0, closed_outline=True)
            # Top: connected chain + one isolated dangling segment
            (root / "Top.GTL").write_text(
                "%MOMM*%\n%FSLAX44Y44*%\n"
                "X100000Y100000D02*\nX200000Y100000D01*\nX200000Y150000D01*\n"
                "X300000Y50000D02*\nX350000Y50000D01*\n"
                "M02*\n",
                encoding="utf-8",
            )
            # Bottom: segment connected through drill via at (20, 15)
            (root / "Bottom.GBL").write_text(
                "%MOMM*%\n%FSLAX44Y44*%\n"
                "X200000Y150000D02*\nX250000Y150000D01*\n"
                "M02*\n",
                encoding="utf-8",
            )
            (root / "Drill.DRL").write_text(
                "M48\nMETRIC,TZ\nT1C0.300\n%\nT1\nX20.000Y15.000\nM30\n",
                encoding="utf-8",
            )
            (root / "BottomSilk.GBO").write_text("%MOMM*%\n%FSLAX44Y44*%\nM02*\n", encoding="utf-8")

            res = audit_gerber(root)
            self.assertTrue(res["success"], res["errors"])
            cc = res["copper_connectivity"]
            self.assertEqual(cc["top_segments"], 3)
            self.assertEqual(cc["bottom_segments"], 1)
            self.assertEqual(cc["via_bridge_count"], 1)
            self.assertEqual(cc["connected_cluster_count"], 2)
            self.assertEqual(cc["isolated_single_segments"], 1)
            self.assertTrue(cc["potential_open_warning"])
            self.assertIn("ISOLATED_COPPER_SEGMENT", {w["code"] for w in res["warnings"]})
            self.assertTrue(any("背面丝印" in msg for msg in res["visual_review_checks"]))


if __name__ == "__main__":
    unittest.main()
