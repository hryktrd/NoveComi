"""JSON file-based storage layer."""
from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Any, Optional


DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))


def _project_dir(project_id: str) -> Path:
    p = DATA_DIR / "projects" / project_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def _projects_index() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR / "projects.json"


# ---------------------------------------------------------------------------
# Projects index
# ---------------------------------------------------------------------------

def load_projects() -> list[dict[str, Any]]:
    idx = _projects_index()
    if not idx.exists():
        return []
    return json.loads(idx.read_text(encoding="utf-8"))


def save_projects(projects: list[dict[str, Any]]) -> None:
    _projects_index().write_text(
        json.dumps(projects, ensure_ascii=False, indent=2), encoding="utf-8"
    )


# ---------------------------------------------------------------------------
# Per-project files
# ---------------------------------------------------------------------------

def load_json(project_id: str, filename: str) -> Optional[dict[str, Any]]:
    path = _project_dir(project_id) / filename
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(project_id: str, filename: str, data: dict[str, Any]) -> None:
    path = _project_dir(project_id) / filename
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_json_list(project_id: str, filename: str) -> list[dict[str, Any]]:
    path = _project_dir(project_id) / filename
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_json_list(project_id: str, filename: str, data: list[dict[str, Any]]) -> None:
    path = _project_dir(project_id) / filename
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def delete_project_dir(project_id: str) -> None:
    import shutil
    p = DATA_DIR / "projects" / project_id
    if p.exists():
        shutil.rmtree(p)
