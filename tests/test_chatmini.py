from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.mini import audit_project, devtools_status, install_devtools, list_capabilities, plan_mini, run_devtools_cli, scaffold_project  # noqa: E402
from chatmaker.mini.cli import execute_request  # noqa: E402


class ChatMiniTests(unittest.TestCase):
    def test_list_capabilities_includes_ble_and_phone_sensors(self):
        result = list_capabilities()
        self.assertTrue(result["success"])
        ids = set(result["capability_ids"])
        self.assertTrue({"ble_hardware", "accelerometer", "compass", "camera_scan", "location_gps", "nfc_tag"} <= ids)
        self.assertEqual(result["ble_contract"]["protocol"], "ble_nus")
        self.assertEqual(result["ble_contract"]["max_packet_bytes"], 20)

    def test_plan_mini_generates_location_permissions_and_ble_contract(self):
        result = plan_mini(
            {
                "goal": "用手机蓝牙控制 ESP32 并上报定位",
                "capabilities": ["ble_hardware", "location_gps", "accelerometer"],
                "board": "esp32-devkit-v1",
            }
        )
        self.assertTrue(result["success"])
        self.assertTrue(result["needs_ble_contract"])
        self.assertIn("getLocation", result["app_json_declarations"]["requiredPrivateInfos"])
        self.assertIn("scope.userLocation", result["app_json_declarations"]["permission"])
        self.assertEqual(result["evidence_gates"]["real_phone_and_hardware_verified"], "unverified")

    def test_scaffold_rejects_raw_gh_id_and_builds_clean_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError) as ctx:
                scaffold_project(Path(tmp) / "bad", appid="gh_12345678abcd")
            self.assertIn("gh_", str(ctx.exception))

            out_dir = Path(tmp) / "demo"
            res = scaffold_project(
                out_dir,
                project_name="BLE Sensor Demo",
                capabilities=["ble_hardware", "accelerometer", "location_gps", "haptics_device"],
                include_ble_firmware=True,
            )
            self.assertTrue(res["success"])
            self.assertTrue((out_dir / "utils" / "ble.js").is_file())
            self.assertTrue((out_dir / "firmware" / "esp32_chatmini_ble.ino").is_file())

            audit = audit_project(out_dir)
            self.assertTrue(audit["success"], audit)
            self.assertEqual(audit["blockers"], [])

    def test_audit_catches_gh_id_secret_leak_missing_location_and_unclosed_wxml(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "broken"
            scaffold_project(proj, capabilities=["accelerometer"])

            # 1. Inject gh_ ID in project.config.json
            cfg_path = proj / "project.config.json"
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg["appid"] = "gh_123456789abc"
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

            # 2. Inject hardcoded AppSecret and wx.getLocation without app.json permission
            (proj / "app.js").write_text(
                'const appSecret = "1234567890abcdef1234567890abcdef";\nwx.getLocation({type:"wgs84"});\n',
                encoding="utf-8",
            )

            # 3. Break WXML closing tag
            (proj / "pages" / "index" / "index.wxml").write_text(
                "<view><text>broken</view>",
                encoding="utf-8",
            )

            audit = audit_project(proj)
            self.assertFalse(audit["success"])
            joined = "\n".join(audit["blockers"])
            self.assertIn("gh_", joined)
            self.assertIn("AppSecret", joined)
            self.assertIn("requiredPrivateInfos", joined)
            self.assertIn("标签未按顺序闭合", joined)

    def test_devtools_status_probes_windows_and_macos_paths(self):
        win_cli = Path("D:/Program Home/微信开发者工具/cli.bat")
        status_win = devtools_status(
            platform_name="win32",
            environ={},
            which=lambda _: None,
            exists=lambda p: p == win_cli or p == win_cli.parent / "微信开发者工具.exe",
        )
        self.assertTrue(status_win["ready"])
        self.assertEqual(status_win["cli_path"], str(win_cli))

        mac_cli = Path("/Applications/wechatwebdevtools.app/Contents/MacOS/cli")
        status_mac = devtools_status(
            platform_name="darwin",
            environ={},
            which=lambda _: None,
            exists=lambda p: p == mac_cli,
        )
        self.assertTrue(status_mac["ready"])

        missing = devtools_status(
            platform_name="win32",
            environ={},
            which=lambda _: None,
            exists=lambda _: False,
        )
        self.assertFalse(missing["ready"])
        self.assertIn("微信开发者工具", missing["user_prompt"])

    def test_install_devtools_requires_explicit_confirmation(self):
        called: list[list[str]] = []

        def fake_runner(cmd, **kwargs):
            called.append(list(cmd))
            return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

        blocked = install_devtools(
            confirmed=False,
            platform_name="win32",
            environ={},
            which=lambda name: "winget.exe" if name == "winget" else None,
            runner=fake_runner,
            exists=lambda _: False,
        )
        self.assertFalse(blocked["success"])
        self.assertEqual(blocked["status"], "confirmation_required")
        self.assertEqual(called, [])

        installed = install_devtools(
            confirmed=True,
            install_dir="D:/Program Home/微信开发者工具",
            platform_name="win32",
            environ={},
            which=lambda name: "winget.exe" if name == "winget" else None,
            runner=fake_runner,
            exists=lambda _: False,
        )
        self.assertTrue(installed["success"])
        self.assertEqual(len(called), 1)
        self.assertIn("Tencent.WeixinDevTools", called[0])
        self.assertIn("D:/Program Home/微信开发者工具", called[0])

    def test_cli_preview_translates_service_port_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            scaffold_project(proj)
            cli_path = Path("D:/Program Home/微信开发者工具/cli.bat")
            res = run_devtools_cli(
                "preview",
                proj,
                output_qr_path=Path(tmp) / "qr.png",
                platform_name="win32",
                environ={},
                which=lambda _: None,
                exists=lambda p: p == cli_path,
                runner=lambda cmd, **kwargs: subprocess.CompletedProcess(
                    cmd,
                    1,
                    stdout="",
                    stderr="Error: service port is disabled",
                ),
            )
            self.assertFalse(res["success"])
            self.assertIn("服务端口", res["beginner_hint"])

    def test_cli_dispatch_list_and_plan(self):
        caps = execute_request({"action": "list-capabilities"})
        self.assertTrue(caps["success"])
        plan = execute_request({"action": "plan-mini", "capabilities": ["ble_hardware", "compass"]})
        self.assertTrue(plan["success"])


if __name__ == "__main__":
    unittest.main()
