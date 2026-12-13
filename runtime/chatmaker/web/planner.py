from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Any

from ..cli_json import load_json_object
from .directions import DesignDirection, suggest_directions, validate_advanced_flag


@dataclass(frozen=True)
class CreativeBrief:
    kind: str
    idea: str = ""
    audience_scene: str = ""
    desired_feeling: str = ""
    core_message: str = ""
    primary_action: str = ""


@dataclass(frozen=True)
class CreativeBriefPlan:
    status: str
    questions: tuple[str, ...]
    directions: tuple[DesignDirection, ...]
    advanced: bool


def _clean(value: str) -> str:
    return value.strip()


def _missing_questions(brief: CreativeBrief) -> list[str]:
    questions: list[str] = []
    if not _clean(brief.idea):
        questions.append("你希望这个网页具体帮助大家完成什么？")
    if not _clean(brief.audience_scene):
        questions.append("谁会在什么场景里使用这个网页？")
    if not (_clean(brief.desired_feeling) or _clean(brief.core_message)):
        questions.append("你希望它让人感到什么，或最想传达哪句话？")
    if not _clean(brief.primary_action):
        questions.append(
            "玩家最主要反复做的动作是什么？"
            if brief.kind == "mini-game"
            else "使用者最重要的一次操作是什么？"
        )
    return questions


def plan_creative_brief(
    brief: CreativeBrief,
    *,
    advanced: bool = False,
) -> CreativeBriefPlan:
    advanced = validate_advanced_flag(advanced)
    questions = _missing_questions(brief)
    if questions:
        return CreativeBriefPlan(
            status="clarify",
            questions=tuple(questions[:2]),
            directions=(),
            advanced=advanced,
        )

    desired = brief.desired_feeling or brief.core_message
    return CreativeBriefPlan(
        status="directions",
        questions=(),
        directions=tuple(
            suggest_directions(
                brief.kind,
                desired_feeling=desired,
                advanced=advanced,
            )
        ),
        advanced=advanced,
    )


def _brief_from_args(brief_json: str | None, brief_file: str | None) -> CreativeBrief:
    payload: dict[str, Any] = load_json_object(
        inline_json=brief_json,
        file_path=brief_file,
        arg_name="--brief-json",
    )
    return CreativeBrief(**payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Clarify a ChatWeb creative brief and return curated directions."
    )
    parser.add_argument("--brief-json", default=None, help="JSON brief object or '-' for stdin.")
    parser.add_argument("--brief-file", default=None, help="UTF-8 JSON brief file path.")
    parser.add_argument(
        "--advanced",
        action="store_true",
        help="Explicitly include the expanded direction catalog.",
    )
    args = parser.parse_args(argv)
    result = plan_creative_brief(_brief_from_args(args.brief_json, args.brief_file), advanced=args.advanced)
    print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
