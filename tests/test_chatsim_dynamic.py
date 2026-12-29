"""Tests for ChatSim V2 dynamic custom-board simulator and offline HTML preview."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from chatmaker import sim
from chatmaker.sim_dynamic import render_dynamic_scene_html, run_scene_tests


SAMPLE_SCENE = {
    "title": "同意键小外设",
    "hint": "按下确认键亮绿灯，再按切换黄灯",
    "board": {"width_mm": 64, "height_mm": 40, "ink": "黑"},
    "fast": 60,
    "initial_state": {"mode": "idle"},
    "inputs": [
        {"ref": "SW1", "type": "button", "name": "同意键"},
        {"ref": "EC1", "type": "encoder", "name": "旋钮", "steps": 2},
        {"ref": "RV1", "type": "analog", "name": "光线", "min": 0, "max": 100, "value": 80},
    ],
    "lights": [
        {"ref": "LED1", "type": "led", "color": "#22c55e"},
        {"ref": "LED2", "type": "led", "color": "#f59e0b"},
    ],
    "outputs": [{"ref": "BZ1", "name": "蜂鸣器"}],
    "rules": [
        {"when": {"event": "press", "ref": "SW1"}, "then": {"light": {"LED1": "#22c55e"}, "set_state": {"mode": "approved"}, "log": "已同意"}},
        {"when": {"event": "turn", "ref": "EC1"}, "then": {"light": {"LED2": "#f59e0b"}, "out": {"BZ1": 1}}},
        {"when": {"event": "set", "ref": "RV1", "value_lt": 30}, "then": {"light": {"LED2": [255, 180, 60]}}},
    ],
    "tests": [
        {
            "name": "按下同意键亮绿灯并记日志",
            "steps": [[0.1, "press", "SW1"], [0.4, "release", "SW1"]],
            "expect": {"lights": {"LED1": "#22c55e"}, "state": {"mode": "approved"}, "log": ["已同意"]},
        },
        {
            "name": "转动旋钮触发黄灯和蜂鸣器",
            "steps": [[0.2, "turn", "EC1", 1]],
            "expect": {"lights": {"LED2": "#f59e0b"}, "out": {"BZ1": 1}},
        },
    ],
}


class ChatSimDynamicTests(unittest.TestCase):
    def test_scene_tests_pass(self) -> None:
        report = run_scene_tests(SAMPLE_SCENE)
        self.assertTrue(report["success"])
        self.assertEqual(report["total"], 2)
        self.assertEqual(report["passed"], 2)

    def test_scene_tests_detect_failure(self) -> None:
        bad = json.loads(json.dumps(SAMPLE_SCENE))
        bad["tests"] = [
            {
                "name": "故意断言失败",
                "steps": [[0.1, "press", "SW1"]],
                "expect": {"lights": {"LED1": [255, 0, 0]}},
            }
        ]
        report = run_scene_tests(bad)
        self.assertFalse(report["success"])
        self.assertEqual(report["failed"], 1)
        self.assertTrue(report["results"][0]["failures"])

    def test_offline_html_has_no_external_cdn(self) -> None:
        html = render_dynamic_scene_html(SAMPLE_SCENE)
        self.assertIn("同意键小外设", html)
        self.assertIn("2/2 通过", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("http://", html)

    def test_cli_scene_test_and_preview(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            scene_file = Path(tmp) / "scene.json"
            out_html = Path(tmp) / "preview.html"
            scene_file.write_text(json.dumps(SAMPLE_SCENE, ensure_ascii=False), encoding="utf-8")
            rc = sim.main(["--scene", str(scene_file), "--test"])
            self.assertEqual(rc, 0)
            rc2 = sim.main(["--scene", str(scene_file), "--output", str(out_html)])
            self.assertEqual(rc2, 0)
            self.assertTrue(out_html.is_file())


if __name__ == "__main__":
    unittest.main()
