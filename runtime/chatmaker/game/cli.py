"""CLI entry point (`chatmaker-game`) for ChatGame chassis listing, planning, and generation."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from chatmaker.web.audit import audit_html_file

from .generator import generate_knowledge_game
from .planner import CHASSIS_CATALOG, KnowledgeGameBrief, plan_knowledge_game
from .style_packs import list_style_packs


def _load_brief(args: argparse.Namespace) -> KnowledgeGameBrief:
    payload: dict[str, Any] = {}
    if getattr(args, "request_json", ""):
        payload = json.loads(args.request_json)
    elif getattr(args, "request_file", ""):
        payload = json.loads(Path(args.request_file).read_text(encoding="utf-8"))

    if not payload:
        raise ValueError("Provide --request-json or --request-file with title, topic, role_verb, normal_rule, misconception_trap.")

    return KnowledgeGameBrief(
        title=str(payload.get("title", "")),
        topic=str(payload.get("topic", "")),
        role_verb=str(payload.get("role_verb", "")),
        normal_rule=str(payload.get("normal_rule", "")),
        misconception_trap=str(payload.get("misconception_trap", "")),
        chassis_id=str(payload.get("chassis_id", "auto")),
        style_id=str(payload.get("style_id", "auto")),
        audience_stage=str(payload.get("audience_stage", "middle-school")),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChatGame specialist CLI")
    parser.add_argument("--action", choices=("list", "plan", "generate", "audit"), required=True)
    parser.add_argument("--request-json", default="")
    parser.add_argument("--request-file", default="")
    parser.add_argument("--output", default="")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--no-headless", action="store_true")
    args = parser.parse_args(argv)

    if args.action == "list":
        data = {
            "chassis": list(CHASSIS_CATALOG),
            "style_packs": [
                {
                    "id": pack.id,
                    "name": pack.name,
                    "mood": pack.mood,
                    "audio_waveform": pack.audio_waveform,
                    "audio_base_hz": pack.audio_base_hz,
                }
                for pack in list_style_packs()
            ],
        }
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    if args.action == "audit":
        if not args.output:
            raise ValueError("--output <path.html> is required for --action audit")
        report = audit_html_file(Path(args.output), kind="mini-game")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if not report.get("errors") else 1

    brief = _load_brief(args)
    if args.action == "plan":
        plan = plan_knowledge_game(brief)
        print(json.dumps(asdict(plan), ensure_ascii=False, indent=2))
        return 0 if plan.status == "ready" else 2

    if not args.output:
        raise ValueError("--output <path.html> is required for --action generate")

    project = generate_knowledge_game(
        brief,
        args.output,
        verify=bool(args.verify),
        run_headless=not bool(args.no_headless),
    )
    print(
        json.dumps(
            {
                "path": str(project.path),
                "chassis_id": project.chassis_id,
                "style_id": project.style_id,
                "plan": asdict(project.plan),
                "evidence": project.evidence,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
