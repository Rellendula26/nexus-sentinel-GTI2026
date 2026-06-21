"""Policy template loader for runtime enforcement."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
POLICY_ROOT = ROOT / "policies"


def load_policy_template(name_or_path: str | None) -> dict[str, Any]:
    if not name_or_path:
        return {}
    candidate = Path(name_or_path)
    if candidate.is_absolute() and candidate.exists():
        return json.loads(candidate.read_text(encoding="utf-8"))

    relative_candidate = ROOT / name_or_path
    if relative_candidate.exists():
        return json.loads(relative_candidate.read_text(encoding="utf-8"))

    template_path = POLICY_ROOT / f"{name_or_path}.json"
    if template_path.exists():
        return json.loads(template_path.read_text(encoding="utf-8"))

    raise FileNotFoundError(f"Policy template not found: {name_or_path}")
