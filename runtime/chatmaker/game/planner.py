"""Knowledge-to-mechanic planner and anti-quiz-shell veto gate for ChatGame."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .style_packs import list_style_packs

CHASSIS_CATALOG: tuple[dict[str, str], ...] = (
    {
        "id": "conveyor-sort",
        "name": "传送带阈值分拣底盘",
        "best_for": "条件判别、物理/化学分类、词性辨析、垃圾分类、实验步骤先后判断",
        "verb": "快速分流或拦截高速到达的样本，把错因陷阱剔出主线",
    },
    {
        "id": "circuit-flow",
        "name": "管路/电路连通与过载底盘",
        "best_for": "串并联电路、水流/物流网络、逻辑门、供能与瓶颈分析",
        "verb": "拨动节点闸刀构建安全通路，避开短路和过载支路",
    },
    {
        "id": "balance-scale",
        "name": "力矩与配重天平底盘",
        "best_for": "杠杆力矩、化学配平、预算/受力平衡、比例比较",
        "verb": "在左右力臂加减砝码配平目标力矩，错误配比会让天平倾覆",
    },
    {
        "id": "timing-wave",
        "name": "节拍时机窗口底盘",
        "best_for": "共振/简谐运动、脉冲控制、反应窗口、规律节律捕捉",
        "verb": "盯紧周期波动信号，在精准规律窗口瞬间出手触发",
    },
    {
        "id": "card-duel",
        "name": "因果卡牌博弈底盘",
        "best_for": "历史事件应对、语法/病句排雷、科学推演反驳、生态对策",
        "verb": "针对桌面抛出的系统状况打出克制规律牌，误区牌会引发反噬",
    },
    {
        "id": "tower-guard",
        "name": "防线布防拦截底盘",
        "best_for": "免疫防线、网络防火墙、生态入侵防控、多阶段灾害拦截",
        "verb": "沿关键通道部署匹配的克制单元拦截对应类型波次",
    },
)

_CHASSIS_IDS = {c["id"] for c in CHASSIS_CATALOG}

_QUIZ_SHELL_RE = re.compile(
    r"(?:选择题|单选题|多选题|题库|刷题|背单词|抽认卡|flashcard|multiple[\s_-]?choice|next[\s_-]?question)",
    re.IGNORECASE,
)
_EXPLICIT_QUIZ_ALLOW_RE = re.compile(r"(?:确实要做选择题测验|explicit_quiz)", re.IGNORECASE)
_STEPPER_RE = re.compile(r"(?:一直点下一步|单按钮看字|阅读翻页)", re.IGNORECASE)


@dataclass(frozen=True)
class KnowledgeGameBrief:
    title: str
    topic: str
    role_verb: str = ""
    normal_rule: str = ""
    misconception_trap: str = ""
    chassis_id: str = "auto"
    style_id: str = "auto"
    audience_stage: str = "middle-school"


@dataclass(frozen=True)
class KnowledgeGamePlan:
    status: str
    questions: tuple[str, ...]
    chassis_id: str
    style_id: str
    veto_reasons: tuple[str, ...]


def validate_game_mechanic_brief(brief: KnowledgeGameBrief) -> list[str]:
    """Six-gate structural check ensuring knowledge lives inside mechanics, not quiz shells."""
    reasons: list[str] = []
    combined = " ".join(
        [brief.title, brief.topic, brief.role_verb, brief.normal_rule, brief.misconception_trap]
    ).strip()

    if not brief.topic.strip():
        reasons.append("missing_topic")
    if _QUIZ_SHELL_RE.search(combined) and not _EXPLICIT_QUIZ_ALLOW_RE.search(combined):
        reasons.append("banned_framing:quiz_or_flashcard_shell")
    if _STEPPER_RE.search(combined):
        reasons.append("banned_framing:single_button_stepper")
    if brief.topic.strip() and brief.role_verb.strip() and not brief.normal_rule.strip():
        reasons.append("outside_the_loop:missing_normal_rule_consequence")
    if brief.topic.strip() and brief.normal_rule.strip() and not brief.misconception_trap.strip():
        reasons.append("ablation_risk:missing_misconception_failure_trap")
    return reasons


def recommend_chassis(brief: KnowledgeGameBrief) -> str:
    if brief.chassis_id and brief.chassis_id != "auto":
        if brief.chassis_id not in _CHASSIS_IDS:
            raise ValueError(f"unknown ChatGame chassis_id: {brief.chassis_id!r}")
        return brief.chassis_id

    text = f"{brief.topic} {brief.role_verb} {brief.normal_rule} {brief.misconception_trap}".lower()
    if any(k in text for k in ("电路", "并联", "串联", "管路", "电压", "电流", "负载", "通路", "逻辑门")):
        return "circuit-flow"
    if any(k in text for k in ("力矩", "杠杆", "天平", "配平", "比例", "平衡", "重心", "支点")):
        return "balance-scale"
    if any(k in text for k in ("节拍", "频率", "波形", "共振", "同步", "窗口", "脉冲")):
        return "timing-wave"
    if any(k in text for k in ("防线", "拦截", "入侵", "免疫", "病毒", "防火墙", "防守", "塔防")):
        return "tower-guard"
    if any(k in text for k in ("卡牌", "对策", "反驳", "史实", "修辞", "博弈", "病句", "出牌")):
        return "card-duel"
    return "conveyor-sort"


def recommend_style(brief: KnowledgeGameBrief) -> str:
    packs = {p.id for p in list_style_packs()}
    if brief.style_id and brief.style_id != "auto":
        if brief.style_id not in packs:
            raise ValueError(f"unknown ChatGame style_id: {brief.style_id!r}")
        return brief.style_id

    text = f"{brief.topic} {brief.role_verb} {brief.audience_stage}".lower()
    if any(k in text for k in ("电路", "并联", "串联", "短路", "过载", "波形", "信号", "电压", "电流", "代码", "编程", "实验舱")):
        return "neon-lab"
    if any(k in text for k in ("历史", "语文", "阅读", "手账", "古诗", "探究", "病句")):
        return "ink-notebook"
    if any(k in text for k in ("小学", "生态", "生物", "黏土", "种子", "日常")):
        return "clay-board"
    return "cozy-pixel"


def plan_knowledge_game(brief: KnowledgeGameBrief) -> KnowledgeGamePlan:
    questions: list[str] = []
    if not brief.topic.strip():
        questions.append("你希望这个小游戏把哪一个知识点或科学规律变成玩家能亲手操控的规则？")
    if not brief.role_verb.strip():
        questions.append("玩家在画面里扮演谁，手上最核心、反复做的动作是什么？")
    if not brief.normal_rule.strip() or not brief.misconception_trap.strip():
        questions.append("遵守规律时会发生什么好结果？如果不小心踩中了哪个常见误区，游戏里会怎么崩盘扣分？")

    vetoes = validate_game_mechanic_brief(brief)
    chassis = recommend_chassis(brief) if brief.topic.strip() else "conveyor-sort"
    style = recommend_style(brief)
    if questions or any(v.startswith("banned_framing") for v in vetoes):
        return KnowledgeGamePlan(
            status="clarify",
            questions=tuple(questions[:2]),
            chassis_id=chassis,
            style_id=style,
            veto_reasons=tuple(vetoes),
        )
    return KnowledgeGamePlan(
        status="ready",
        questions=(),
        chassis_id=chassis,
        style_id=style,
        veto_reasons=tuple(vetoes),
    )
