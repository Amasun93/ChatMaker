"""Shared JSON request loader supporting inline JSON, stdin ('-'), and UTF-8 files."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any


def load_json_object(
    *,
    inline_json: str | None = None,
    file_path: str | Path | None = None,
    arg_name: str = "--request-json",
) -> dict[str, Any]:
    """Load a JSON object from file_path, stdin ('-'), or inline JSON text."""
    if file_path is not None and str(file_path).strip():
        raw = Path(str(file_path)).expanduser().read_text(encoding="utf-8-sig")
    elif inline_json is not None:
        text = str(inline_json)
        raw = sys.stdin.read() if text.strip() == "-" else text
    else:
        raise ValueError(f"missing {arg_name} or --request-file")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise ValueError("request must be an object")
    return payload


def print_json_utf8(payload: Any, *, indent: int | None = None) -> None:
    """Print JSON without crashing on legacy Windows encodings such as cp1252."""
    text = json.dumps(payload, ensure_ascii=False, indent=indent) + "\n"
    try:
        sys.stdout.write(text)
    except UnicodeEncodeError:
        if hasattr(sys.stdout, "buffer"):
            sys.stdout.buffer.write(text.encode("utf-8", errors="replace"))
        else:
            sys.stdout.write(json.dumps(payload, ensure_ascii=True, indent=indent) + "\n")
    sys.stdout.flush()
