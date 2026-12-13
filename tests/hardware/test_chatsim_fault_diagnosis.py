from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "runtime") not in sys.path:
    sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker import sim  # noqa: E402


class ChatSimFaultDiagnosisTests(unittest.TestCase):
    def test_all_three_board_families_embed_fault_diagnosis_and_boundary_notes(self):
        expected_faults = {
            "uno-r3-button-led": ("uno-r3", ["missing-gnd", "wrong-pin"]),
            "uno-r3-button-oled": ("uno-r3", ["missing-gnd", "wrong-pin", "swapped-i2c"]),
            "uno-r3-knob-led": ("uno-r3", ["floating-gnd", "missing-resistor", "wrong-pwm-pin"]),
            "esp32-devkit-knob-led": ("esp32", ["floating-gnd", "missing-resistor", "adc-5v-overvoltage"]),
            "waveshare-v2-touch-greeting": ("esp32", ["backlight-off", "wrong-touch-bus"]),
            "starcore-oled-greeting": ("starcore", ["loose-gnd", "swapped-sda-scl"]),
            "starcore-rgb-lab": ("starcore", ["button-sv-reversed", "rgb-missing-vcc", "rgb-channel-swap"]),
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for demo_id, (family, fault_codes) in expected_faults.items():
                with self.subTest(demo=demo_id):
                    result = sim.run_demo(demo_id, runtime_root=root, output=None, open_browser=False)
                    self.assertTrue(result["success"], result)
                    text = Path(result["preview"]["path"]).read_text(encoding="utf-8")
                    self.assertIn('id="fault-select"', text)
                    self.assertIn("data-chatsim-fault", text)
                    self.assertIn("data-chatsim-boundary", text)
                    self.assertIn("window.__CHATSIM_DIAG__", text)
                    self.assertIn(family, text)
                    self.assertNotIn("https://", text)
                    self.assertNotIn('<script src="http', text)
                    for code in fault_codes:
                        self.assertIn(code, text)


if __name__ == "__main__":
    unittest.main()
