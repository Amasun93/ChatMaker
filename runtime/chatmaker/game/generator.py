"""ChatGame single-file knowledge game generator with static & runtime audit enforcement."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from chatmaker.web.audit import audit_html_file
from chatmaker.web.verifier import verify_web_project

from .chassis import render_game_html
from .planner import KnowledgeGameBrief, KnowledgeGamePlan, plan_knowledge_game


@dataclass(frozen=True)
class GeneratedGameProject:
    path: Path
    chassis_id: str
    style_id: str
    plan: KnowledgeGamePlan
    evidence: dict[str, Any]


def generate_knowledge_game(
    brief: KnowledgeGameBrief,
    output: str | Path,
    *,
    verify: bool = False,
    run_headless: bool = True,
) -> GeneratedGameProject:
    """Plan, render, audit, and optionally headless-verify a single-file ChatGame project."""
    plan = plan_knowledge_game(brief)
    if plan.status != "ready":
        raise ValueError(
            "ChatGame brief did not pass the 6-gate anti-quiz mechanic check: "
            + ", ".join(plan.veto_reasons or plan.questions)
        )

    out_path = Path(output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html_text = render_game_html(
        title=brief.title,
        topic=brief.topic,
        role_verb=brief.role_verb,
        normal_rule=brief.normal_rule,
        misconception_trap=brief.misconception_trap,
        plan=plan,
    )
    out_path.write_text(html_text, encoding="utf-8")

    audit = audit_html_file(out_path, kind="mini-game")
    if audit["errors"] or audit["warnings"]:
        raise ValueError(
            f"Generated ChatGame failed audit ({len(audit['errors'])} errors, {len(audit['warnings'])} warnings): "
            f"errors={audit['errors']} warnings={audit['warnings']}"
        )

    evidence: dict[str, Any] = {"audit": audit}
    if verify:
        verification = verify_web_project(
            out_path,
            kind="mini-game",
            prompt=f"{brief.title} {brief.topic}",
            run_headless=run_headless,
        )
        evidence["verification"] = verification
        if verification.get("anti_quiz_framing") == "failed" or verification.get("static_contract") == "failed":
            raise ValueError(f"Generated ChatGame failed verification: {verification}")

    return GeneratedGameProject(
        path=out_path,
        chassis_id=plan.chassis_id,
        style_id=plan.style_id,
        plan=plan,
        evidence=evidence,
    )
