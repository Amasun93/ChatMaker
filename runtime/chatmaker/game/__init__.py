"""ChatGame: zero-CDN knowledge-to-game specialist module for ChatMaker.

Architecture inspired by HKUDS/Game-Anything (MIT License):
- Knowledge-to-mechanic translation (Practitioner/Verb + Normal Rule + Misconception Trap)
- Six anti-quiz-shell veto gates (blocks passive A/B/C/D wrappers)
- Procedural offline style packs (Look Contract) + 6 reusable discipline chassis
- Shared `window.__CM__` pure-rules testing hook + Study Buddy postMessage telemetry
"""

from __future__ import annotations

from . import cli
from .generator import GeneratedGameProject, generate_knowledge_game
from .planner import (
    CHASSIS_CATALOG,
    KnowledgeGameBrief,
    KnowledgeGamePlan,
    plan_knowledge_game,
    recommend_chassis,
    recommend_style,
    validate_game_mechanic_brief,
)
from .style_packs import StylePack, get_style_pack, list_style_packs

__all__ = [
    "CHASSIS_CATALOG",
    "GeneratedGameProject",
    "KnowledgeGameBrief",
    "KnowledgeGamePlan",
    "StylePack",
    "cli",
    "generate_knowledge_game",
    "get_style_pack",
    "list_style_packs",
    "plan_knowledge_game",
    "recommend_chassis",
    "recommend_style",
    "validate_game_mechanic_brief",
]
