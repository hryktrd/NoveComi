"""Comic API router."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.core.models import GenerateComicRequest
from services.core.project_manager import get_project, get_episode
from services.core.storage import load_json, save_json
from .panel_builder import generate_comic
from .layout import build_layout


router = APIRouter(prefix="/api/comic", tags=["comic"])


@router.get("/{project_id}")
async def list_comics(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    from services.core.project_manager import list_episodes
    episodes = list_episodes(project_id)
    result = []
    for ep in episodes:
        comic_data = load_json(project_id, f"comic_{ep.id}.json")
        result.append({
            "episode": ep.model_dump(),
            "comic": comic_data,
        })
    return result


@router.get("/{project_id}/{episode_id}")
async def get_comic(project_id: str, episode_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    data = load_json(project_id, f"comic_{episode_id}.json")
    if not data:
        raise HTTPException(404, "Comic not found")
    return data


@router.post("/{project_id}/generate")
async def generate(project_id: str, request: GenerateComicRequest):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    if not get_episode(project_id, request.episode_id):
        raise HTTPException(404, "Episode not found")
    try:
        comic = await generate_comic(project_id, request)
        return comic
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:
        raise HTTPException(500, f"Comic generation failed: {e}")


@router.get("/{project_id}/{episode_id}/layout")
async def get_layout(project_id: str, episode_id: str, layout_type: str = "paper"):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    data = load_json(project_id, f"comic_{episode_id}.json")
    if not data:
        raise HTTPException(404, "Comic not found")
    from services.core.models import Comic
    comic = Comic(**data)
    comic.layout_type = layout_type
    return build_layout(comic)


@router.delete("/{project_id}/{episode_id}")
async def delete_comic(project_id: str, episode_id: str):
    import os
    from pathlib import Path
    from services.core.storage import DATA_DIR
    path = DATA_DIR / "projects" / project_id / f"comic_{episode_id}.json"
    if path.exists():
        os.remove(path)
        return {"deleted": True}
    raise HTTPException(404, "Comic not found")
