"""Simple file-based task status store."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def status_path(task_id: str) -> Path:
    return EXPORT_DIR / f"{task_id}.json"


def write_status(task_id: str, status: dict[str, Any]) -> None:
    status_path(task_id).write_text(json.dumps(status, ensure_ascii=False), encoding="utf-8")


def read_status(task_id: str) -> dict[str, Any] | None:
    path = status_path(task_id)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
