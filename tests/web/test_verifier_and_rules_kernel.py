from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "runtime") not in sys.path:
    sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.web.generator import WebProjectRequest, generate_single_file  # noqa: E402
from chatmaker.web.verifier import check_anti_quiz_framing, verify_web_project  # noqa: E402


class ChatWebVerifierAndRulesKernelTests(unittest.TestCase):
    def test_games_expose_deterministic_rules_kernel_and_keep_default_contract(self):
        for direction_id in ("reaction-rush", "dodge-collect", "drag-puzzle"):
            with self.subTest(direction_id=direction_id), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / f"{direction_id}.html"
                req = WebProjectRequest(
                    kind="mini-game",
                    title="星光物理挑战",
                    prompt="控制角色响应目标并理解惯性代价。",
                    primary_label="开始游戏",
                    direction_id=direction_id,
                )
                project = generate_single_file(req, output)
                text = output.read_text(encoding="utf-8")
                self.assertIn("window.__CM__", text)
                self.assertIn("legalActions", text)
                self.assertIn("reset:", text)
                self.assertIn("step:", text)
                self.assertEqual(project.evidence["browser_interaction"], "unverified")

                verified_proj = generate_single_file(req, output, verify=True, run_headless=False)
                self.assertEqual(verified_proj.evidence["static_contract"], "verified")
                self.assertEqual(verified_proj.evidence["anti_quiz_framing"], "verified")
                self.assertEqual(verified_proj.evidence["browser_interaction"], "unverified")

    def test_anti_quiz_framing_rejects_quiz_shell_unless_explicitly_requested(self):
        quiz_html = """<!doctype html><html><head><style></style></head><body>
        <main aria-live="polite"><form>
          <p>第一题：哪个引脚是地线？</p>
          <label><input type="radio" name="q1"> A. 5V</label>
          <label><input type="radio" name="q1"> B. GND</label>
          <label><input type="radio" name="q1"> C. A0</label>
          <label><input type="radio" name="q1"> D. D2</label>
          <button>下一题</button>
        </form></main><script></script></body></html>"""

        blocked = check_anti_quiz_framing("mini-game", "做一个帮助理解电路闭合回路的互动小游戏", quiz_html)
        self.assertFalse(blocked["passed"])
        self.assertIn("quiz_radio_options_detected", blocked["violations"])

        explicit = check_anti_quiz_framing("mini-game", "做一个电路选择题测验", quiz_html)
        self.assertTrue(explicit["passed"])

        with tempfile.TemporaryDirectory() as directory:
            bad_path = Path(directory) / "bad.html"
            bad_path.write_text(quiz_html, encoding="utf-8")
            rep = verify_web_project(bad_path, kind="mini-game", prompt="做一个太空探索游戏", run_headless=False)
            self.assertEqual(rep["static_contract"], "failed")
            self.assertEqual(rep["anti_quiz_framing"], "failed")


if __name__ == "__main__":
    unittest.main()
