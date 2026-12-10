from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "runtime") not in sys.path:
    sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.hardware import esp_mosaico  # noqa: E402


def _create_fake_env(root: Path, *, short_tools: bool = True, complete: bool = True) -> dict[str, str]:
    idf_path = root / "esp-idf-mosaico"
    tools_path = root / ("et" if short_tools else "very_long_user_profile_directory_name/sub/.espressif")
    vibe_dir = root / "esp-mosaico-vibe"
    (vibe_dir / "projects" / "rocket_blackbox").mkdir(parents=True, exist_ok=True)
    if complete:
        idf_path.mkdir(parents=True, exist_ok=True)
        (idf_path / "export.ps1").write_text("", encoding="utf-8")
        (idf_path / "export.sh").write_text("", encoding="utf-8")
        tools_path.mkdir(parents=True, exist_ok=True)
        (tools_path / "idf-env.json").write_text("{}", encoding="utf-8")
        (vibe_dir / "mosaico.py").write_text("", encoding="utf-8")
    return {
        "idf_path": str(idf_path),
        "idf_tools_path": str(tools_path),
        "vibe_dir": str(vibe_dir),
    }


class EspMosaicoTests(unittest.TestCase):
    def test_windows_short_path_guard_flags_long_and_reparse_paths(self):
        short_res = esp_mosaico.check_windows_tools_path(r"D:\et", is_windows=True, reparse_checker=lambda _: False)
        self.assertTrue(short_res["ok"])

        long_res = esp_mosaico.check_windows_tools_path(
            r"C:\Users\s5743\.espressif",
            is_windows=True,
            reparse_checker=lambda _: False,
        )
        self.assertFalse(long_res["ok"])
        self.assertEqual(long_res["risk_code"], "windows_max_path_risk")

        link_res = esp_mosaico.check_windows_tools_path(
            r"D:\et",
            is_windows=True,
            reparse_checker=lambda _: True,
        )
        self.assertFalse(link_res["ok"])
        self.assertEqual(link_res["risk_code"], "windows_reparse_path_risk")

    def test_prepare_environment_dry_run_reuses_ready_toolchain(self):
        with tempfile.TemporaryDirectory(prefix="et_") as tmp:
            paths = _create_fake_env(Path(tmp), short_tools=True, complete=True)
            res = esp_mosaico.execute_request(
                {"action": "prepare-environment", "dry_run": True, **paths},
                is_windows=False,
            )
            self.assertTrue(res["success"])
            self.assertTrue(res["already_ready"])
            self.assertFalse(res["download_needed"])
            self.assertEqual(res["missing"], [])

    def test_prepare_environment_dry_run_reports_missing_steps(self):
        with tempfile.TemporaryDirectory(prefix="et_") as tmp:
            paths = _create_fake_env(Path(tmp), short_tools=True, complete=False)
            res = esp_mosaico.execute_request(
                {"action": "prepare-environment", "dry_run": True, **paths},
                is_windows=False,
            )
            self.assertTrue(res["success"])
            self.assertFalse(res["already_ready"])
            self.assertTrue(res["download_needed"])
            self.assertEqual(res["missing"], ["esp-idf-mosaico", "esp32s31-tools", "esp-mosaico-vibe"])
            self.assertEqual(len(res["first_time_setup_steps"]), 3)

    def test_doctor_invokes_mosaico_doctor_and_parses_devices(self):
        with tempfile.TemporaryDirectory(prefix="et_") as tmp:
            paths = _create_fake_env(Path(tmp), short_tools=True, complete=True)
            seen: list[str] = []

            def fake_runner(cmd, _env):
                seen.append(" ".join(cmd))
                return {
                    "returncode": 0,
                    "stdout": json.dumps(
                        {"ok": True, "iris": {"devices": [{"path": "COM7", "serial_number": "1C2904D09344"}]}}
                    ),
                    "stderr": "",
                }

            res = esp_mosaico.execute_request({"action": "doctor", **paths}, runner=fake_runner, is_windows=False)
            self.assertTrue(res["success"])
            self.assertTrue(res["ready_for_compile"])
            self.assertEqual(len(res["devices"]), 1)
            self.assertIn("mosaico.py doctor --json", seen[0])

    def test_upload_requires_project_name(self):
        with tempfile.TemporaryDirectory(prefix="et_") as tmp:
            paths = _create_fake_env(Path(tmp), short_tools=True, complete=True)
            res = esp_mosaico.execute_request({"action": "upload", **paths}, is_windows=False)
            self.assertFalse(res["success"])
            self.assertEqual(res["error"], "project_required")

    def test_upload_reconciles_orphaned_gateway_and_uses_iris_system_update_only(self):
        with tempfile.TemporaryDirectory(prefix="et_") as tmp:
            paths = _create_fake_env(Path(tmp), short_tools=True, complete=True)
            commands: list[str] = []

            def fake_runner(cmd, _env):
                joined = " ".join(cmd)
                commands.append(joined)
                if "iris status --all --json" in joined:
                    return {
                        "returncode": 0,
                        "stdout": json.dumps(
                            {"gateways": [{"state": "orphaned", "device_ids": ["4553502d4952495301001c2904d09344"]}]}
                        ),
                        "stderr": "",
                    }
                if "iris reconcile" in joined:
                    return {"returncode": 0, "stdout": '{"reconciled": "device:4553502d4952495301001c2904d09344"}', "stderr": ""}
                return {
                    "returncode": 0,
                    "stdout": "\n".join(
                        [
                            "iris system-update: succeeded",
                            json.dumps(
                                {
                                    "ok": True,
                                    "device": {
                                        "firmware_mode": "normal",
                                        "project_name": "rocket_blackbox",
                                        "crash_count": 0,
                                    },
                                }
                            ),
                        ]
                    ),
                    "stderr": "",
                }

            res = esp_mosaico.execute_request(
                {"action": "upload", "project": "rocket_blackbox", **paths},
                runner=fake_runner,
                is_windows=False,
            )
            self.assertTrue(res["success"])
            self.assertTrue(res["code_compiled"])
            self.assertTrue(res["firmware_uploaded"])
            self.assertFalse(res["physical_effect_verified"])
            self.assertEqual(res["reconciled_devices"], ["4553502d4952495301001c2904d09344"])
            self.assertEqual(res["device_status"]["device"]["firmware_mode"], "normal")
            all_cmds = "\n".join(commands)
            self.assertIn("iris system-update", all_cmds)
            self.assertNotIn("idf.py flash", all_cmds)
            self.assertNotIn("esptool write-flash", all_cmds)


if __name__ == "__main__":
    unittest.main()
