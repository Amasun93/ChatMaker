"""Unit and integration tests for the ChatGame specialist."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "runtime"))

from chatmaker.game import (  # noqa: E402
    CHASSIS_CATALOG,
    KnowledgeGameBrief,
    cli as game_cli,
    generate_knowledge_game,
    list_style_packs,
    plan_knowledge_game,
)
from chatmaker.route import execute_request  # noqa: E402
from chatmaker.web.audit import audit_html_file  # noqa: E402


class ChatGameTests(unittest.TestCase):
    def test_route_standalone_and_combined_game_intent(self):
        solo = execute_request({"game": {"topic": "串联并联过载保护", "chassis": "circuit-flow"}})
        self.assertTrue(solo["success"])
        self.assertEqual(solo["route"], "game")
        self.assertEqual(solo["specialists"], ["chatgame"])

        blocked = execute_request({"hardware": {"board": "esp32-devkit-v1"}, "game": {"topic": "力矩平衡"}})
        self.assertFalse(blocked["success"])
        self.assertEqual(blocked["route"], "combined")
        self.assertEqual(blocked["specialists"], ["chatduino", "chatgame"])
        self.assertEqual(blocked["contract_requirements"], ["transport", "request_response_or_message_interaction"])

        ready = execute_request(
            {
                "hardware": {"board": "esp32-devkit-v1"},
                "game": {"topic": "共振时机窗口"},
                "communication_contract": {
                    "transport": "serial",
                    "interactions": [{"request": "PING", "response": "PONG"}],
                },
            }
        )
        self.assertTrue(ready["success"])
        self.assertEqual(ready["specialists"], ["chatduino", "chatgame"])

    def test_six_gate_critic_vetoes_quiz_shells_and_incomplete_briefs(self):
        quiz_brief = KnowledgeGameBrief(
            title="物理知识选择题挑战",
            topic="牛顿第二定律",
            role_verb="点击ABCD选项答题",
            normal_rule="答对进入下一题",
            misconception_trap="选错扣分",
        )
        quiz_plan = plan_knowledge_game(quiz_brief)
        self.assertEqual(quiz_plan.status, "clarify")
        self.assertIn("banned_framing:quiz_or_flashcard_shell", quiz_plan.veto_reasons)

        incomplete_brief = KnowledgeGameBrief(
            title="电路实验室",
            topic="并联分流",
            role_verb="拨动闸刀",
        )
        inc_plan = plan_knowledge_game(incomplete_brief)
        self.assertEqual(inc_plan.status, "clarify")
        self.assertIn("outside_the_loop:missing_normal_rule_consequence", inc_plan.veto_reasons)

        valid_brief = KnowledgeGameBrief(
            title="安全回路闸刀战",
            topic="并联短路与过载",
            role_verb="合上额定负载通路闸刀",
            normal_rule="按负载支路接通时电流均衡、灯泡全亮得分",
            misconception_trap="直接短接电源正负极会触发过载保护器立刻跳闸",
        )
        ready_plan = plan_knowledge_game(valid_brief)
        self.assertEqual(ready_plan.status, "ready")
        self.assertEqual(ready_plan.chassis_id, "circuit-flow")
        self.assertEqual(ready_plan.style_id, "neon-lab")
        self.assertEqual(ready_plan.veto_reasons, ())

    def test_all_six_chassis_across_all_four_styles_generate_clean_audit_html(self):
        styles = [pack.id for pack in list_style_packs()]
        self.assertEqual(len(CHASSIS_CATALOG), 6)
        self.assertEqual(len(styles), 4)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for idx, chassis in enumerate(CHASSIS_CATALOG):
                style_id = styles[idx % len(styles)]
                brief = KnowledgeGameBrief(
                    title=f"{chassis['name']} 演示",
                    topic=f"{chassis['id']} 核心机制",
                    role_verb=chassis["verb"],
                    normal_rule="遵循学科规律触发正反馈稳态加分",
                    misconception_trap="踩中常见误区导致稳态值下降与警报反噬",
                    chassis_id=chassis["id"],
                    style_id=style_id,
                )
                out_file = tmp_dir / f"{chassis['id']}.html"
                project = generate_knowledge_game(brief, out_file, verify=False)
                self.assertEqual(project.chassis_id, chassis["id"])
                self.assertEqual(project.style_id, style_id)
                audit = audit_html_file(out_file, kind="mini-game")
                self.assertEqual(len(audit["errors"]), 0, audit["errors"])
                self.assertEqual(len(audit["warnings"]), 0, audit["warnings"])
                text = out_file.read_text(encoding="utf-8")
                self.assertIn("window.__CM__", text)
                self.assertIn("chatgame:telemetry", text)
                self.assertNotIn("http://", text)
                self.assertNotIn("https://", text)

    def test_cli_list_and_generate(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = game_cli.main(["--action", "list"])
        self.assertEqual(rc, 0)
        catalog = json.loads(buf.getvalue())
        self.assertEqual(len(catalog["chassis"]), 6)
        self.assertEqual(len(catalog["style_packs"]), 4)

        with tempfile.TemporaryDirectory() as tmp:
            req_path = Path(tmp) / "brief.json"
            out_path = Path(tmp) / "scale.html"
            req_path.write_text(
                json.dumps(
                    {
                        "title": "杠杆天平配平战",
                        "topic": "杠杆力矩平衡",
                        "role_verb": "调整右臂砝码位置与配重",
                        "normal_rule": "力与力臂乘积相等时天平水平锁定",
                        "misconception_trap": "只数砝码重量忽略力臂会导致瞬间倾覆",
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            gen_buf = io.StringIO()
            with redirect_stdout(gen_buf):
                rc_gen = game_cli.main(
                    ["--action", "generate", "--request-file", str(req_path), "--output", str(out_path)]
                )
            self.assertEqual(rc_gen, 0)
            payload = json.loads(gen_buf.getvalue())
            self.assertEqual(payload["chassis_id"], "balance-scale")
            self.assertTrue(out_path.is_file())


if __name__ == "__main__":
    unittest.main()
