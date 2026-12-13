from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

if __package__ in {None, ""}:  # Allow direct execution from a checked-out release folder.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from chatmaker.catalog import get_catalog_record
    from chatmaker.cli_json import load_json_object
    from chatmaker.knowledge_semantics import BOARD_IDS as KNOWLEDGE_BOARD_IDS
    from chatmaker.sim_catalog import load_catalog as load_sim_catalog
else:
    from .catalog import get_catalog_record
    from .cli_json import load_json_object
    from .knowledge_semantics import BOARD_IDS as KNOWLEDGE_BOARD_IDS
    from .sim_catalog import load_catalog as load_sim_catalog


def _has_hardware_intent(request: dict[str, Any]) -> bool:
    hardware = request.get("hardware")
    return isinstance(hardware, dict) and any(hardware.values())


def _has_web_intent(request: dict[str, Any]) -> bool:
    web = request.get("web")
    return isinstance(web, dict) and any(web.values())


def _has_cad_intent(request: dict[str, Any]) -> bool:
    cad = request.get("cad")
    return isinstance(cad, dict) and any(cad.values())


def _has_pcb_intent(request: dict[str, Any]) -> bool:
    pcb = request.get("pcb")
    return isinstance(pcb, dict) and any(pcb.values())


def _has_mini_intent(request: dict[str, Any]) -> bool:
    mini = request.get("mini")
    return isinstance(mini, dict) and any(mini.values())


def _has_game_intent(request: dict[str, Any]) -> bool:
    game = request.get("game")
    return isinstance(game, dict) and any(game.values())


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _has_contract_transport(contract: Any) -> bool:
    return isinstance(contract, dict) and _is_nonempty_string(contract.get("transport"))


def _has_contract_interaction(contract: Any) -> bool:
    if not isinstance(contract, dict):
        return False
    interactions = contract.get("interactions")
    if not isinstance(interactions, list):
        return False
    for interaction in interactions:
        if not isinstance(interaction, dict):
            continue
        has_request_response = _is_nonempty_string(
            interaction.get("request")
        ) and _is_nonempty_string(interaction.get("response"))
        has_message = _is_nonempty_string(interaction.get("message"))
        if has_request_response or has_message:
            return True
    return False


def chatweb_knowledge_requests_for_intent(
    request: dict[str, Any],
    *,
    board_id: str,
) -> list[dict[str, str]]:
    if not _has_web_intent(request) or not _has_hardware_intent(request):
        return []
    return [
        {
            "action": "section",
            "board_id": board_id,
            "consumer": "chatweb",
            "section_id": "web-and-protocol",
        }
    ]


def _exact_board_id(request: dict[str, Any]) -> str | None:
    hardware = request.get("hardware")
    if not isinstance(hardware, dict):
        return None
    board_id = hardware.get("board")
    if not _is_nonempty_string(board_id):
        return None
    normalized = board_id.strip()
    record = get_catalog_record(normalized)
    if not record.get("success"):
        return None
    if record.get("record", {}).get("kind") != "board":
        return None
    return normalized


def _planned_knowledge_requests(
    request: dict[str, Any],
    *,
    route_result: dict[str, Any],
) -> list[dict[str, str]]:
    if not route_result.get("success"):
        return []
    if route_result.get("route") != "combined":
        return []
    board_id = _exact_board_id(request)
    if board_id is None or board_id not in KNOWLEDGE_BOARD_IDS:
        return []
    return chatweb_knowledge_requests_for_intent(request, board_id=board_id)


def route_project_intent(request: dict[str, Any]) -> dict[str, Any]:
    if request.get("simulation") is True:
        board_id = _exact_board_id(request)
        catalog = load_sim_catalog()
        board = next((entry for entry in catalog["boards"] if entry["id"] == board_id), None)
        revision = request["hardware"].get("revision") if board else None
        required_revision = board.get("revision") if board else None
        revision_matches = required_revision is None or (
            isinstance(revision, str) and revision.strip().lower() == required_revision
        )
        ready = board is not None and revision_matches
        result = {
            "success": ready,
            "route": "simulation",
            "status": "ready" if ready else "blocked",
            "stage": "routed" if ready else "planning",
            "specialists": ["chatduino", "chatsim"] if ready else [],
            "supported_boards": [entry["id"] for entry in catalog["boards"]],
            "contract_requirements": [],
            "evidence_boundaries": {"physical_effect_requires_separate_verification": True},
        }
        if ready:
            result["demos"] = [entry for entry in catalog["demos"] if entry["board"] == board_id]
            result["libraries"] = [name for name, entry in catalog["libraries"].items() if board_id in entry["boards"]]
        elif required_revision:
            result["required_revision"] = required_revision
        return result
    has_hardware = _has_hardware_intent(request)
    has_web = _has_web_intent(request)
    has_mini = _has_mini_intent(request)
    has_game = _has_game_intent(request)
    has_cad = _has_cad_intent(request)
    has_pcb = _has_pcb_intent(request)

    if has_hardware and (has_web or has_mini or has_game):
        contract = request.get("communication_contract")
        requirements: list[str] = []
        if not _has_contract_transport(contract):
            requirements.append("transport")
        if not _has_contract_interaction(contract):
            requirements.append("request_response_or_message_interaction")
        success = not requirements
        evidence_boundaries: dict[str, Any] = {
            "hardware_effect_requires_separate_verification": True,
        }
        if has_web:
            evidence_boundaries["page_rendering_is_web_only"] = True
        if has_mini:
            evidence_boundaries["miniprogram_code_is_software_only"] = True
        if has_game:
            evidence_boundaries["game_rendering_is_browser_only"] = True
        result = {
            "success": success,
            "route": "combined",
            "status": "ready" if success else "blocked",
            "stage": "routed" if success else "planning",
            "specialists": ["chatduino"]
            + (["chatweb"] if has_web else [])
            + (["chatgame"] if has_game else [])
            + (["chatmini"] if has_mini else [])
            + (["chatcad"] if has_cad else [])
            + (["chatpcb"] if has_pcb else []),
            "contract_requirements": requirements,
            "evidence_boundaries": evidence_boundaries,
        }
        if not success:
            result["missing"] = requirements
        return result

    if has_pcb and (has_hardware or has_web or has_mini or has_game or has_cad):
        return {
            "success": True,
            "route": "combined",
            "status": "ready",
            "stage": "routed",
            "specialists": (["chatduino"] if has_hardware else [])
            + (["chatweb"] if has_web else [])
            + (["chatgame"] if has_game else [])
            + (["chatmini"] if has_mini else [])
            + (["chatcad"] if has_cad else [])
            + ["chatpcb"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "generated_pcb_files_require_physical_bringup": True,
                "hardware_effect_requires_separate_verification": True,
            },
        }

    if has_cad and (has_hardware or has_web or has_mini or has_game):
        return {
            "success": True,
            "route": "combined",
            "status": "ready",
            "stage": "routed",
            "specialists": (["chatduino"] if has_hardware else [])
            + (["chatweb"] if has_web else [])
            + (["chatgame"] if has_game else [])
            + (["chatmini"] if has_mini else [])
            + ["chatcad"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "generated_geometry_is_software_only": True,
                "physical_fit_requires_separate_verification": True,
            },
        }

    if has_mini and (has_web or has_game):
        return {
            "success": True,
            "route": "combined",
            "status": "ready",
            "stage": "routed",
            "specialists": (["chatweb"] if has_web else [])
            + (["chatgame"] if has_game else [])
            + ["chatmini"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "miniprogram_code_is_software_only": True,
            },
        }

    if has_game and has_web:
        return {
            "success": True,
            "route": "combined",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatweb", "chatgame"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "game_rendering_is_browser_only": True,
            },
        }

    if has_mini:
        return {
            "success": True,
            "route": "mini",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatmini"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "miniprogram_code_is_software_only": True,
                "real_phone_verification_required": True,
            },
        }

    if has_pcb:
        return {
            "success": True,
            "route": "pcb",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatpcb"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "generated_pcb_files_require_physical_bringup": True,
            },
        }

    if has_hardware:
        return {
            "success": True,
            "route": "hardware",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatduino"],
            "contract_requirements": [],
        }

    if has_web:
        return {
            "success": True,
            "route": "web",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatweb"],
            "contract_requirements": [],
        }

    if has_game:
        return {
            "success": True,
            "route": "game",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatgame"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "game_rendering_is_browser_only": True,
                "learning_mastery_requires_gameplay_evidence": True,
            },
        }

    if has_cad:
        return {
            "success": True,
            "route": "cad",
            "status": "ready",
            "stage": "routed",
            "specialists": ["chatcad"],
            "contract_requirements": [],
            "evidence_boundaries": {
                "generated_geometry_is_software_only": True,
                "physical_fit_requires_separate_verification": True,
            },
        }

    return {
        "success": False,
        "route": "clarify",
        "status": "blocked",
        "stage": "clarify",
        "specialists": [],
        "contract_requirements": [],
        "missing": ["hardware_web_or_cad_outcome"],
    }


def execute_request(request: dict[str, Any]) -> dict[str, Any]:
    result = route_project_intent(request)
    result["knowledge_requests"] = _planned_knowledge_requests(
        request,
        route_result=result,
    )
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Route structured ChatMaker project intent.")
    parser.add_argument("--request-json", default=None, help="JSON request object or '-' for stdin.")
    parser.add_argument("--request-file", default=None, help="UTF-8 JSON file path (safe on Windows PowerShell).")
    args = parser.parse_args(argv)
    try:
        request = load_json_object(inline_json=args.request_json, file_path=args.request_file)
        result = execute_request(request)
    except Exception as exc:
        result = {
            "success": False,
            "route": "clarify",
            "status": "blocked",
            "stage": "clarify",
            "error": "route_request_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
