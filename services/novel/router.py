"""Novel API router."""
from __future__ import annotations
import json
import re
from typing import Optional


def _extract_json_str(raw: str) -> str:
    """コードブロックまたは裸のJSONオブジェクトを取り出す。"""
    m = re.search(r"```(?:json)?\s*(.*?)\s*```", raw, re.DOTALL)
    if m:
        return m.group(1).strip()
    m = re.search(r"\{.*", raw, re.DOTALL)
    if m:
        return m.group(0).strip()
    return raw.strip()


def _close_open_brackets(s: str) -> str:
    """Open brackets in s (ignoring string contents) and append matching closers."""
    stack: list[str] = []
    in_string = False
    escape_next = False
    for ch in s:
        if escape_next:
            escape_next = False
            continue
        if ch == "\\" and in_string:
            escape_next = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in ("{", "["):
            stack.append(ch)
        elif ch in ("}", "]") and stack:
            stack.pop()
    closing = {"{": "}", "[": "]"}
    for b in reversed(stack):
        s += closing[b]
    return s


def _repair_json(s: str) -> str:
    """途中で壊れたJSONを修復する。最長の有効プレフィックスを試みる。"""
    s = s.strip()

    # Collect positions of all closing brackets outside strings
    bracket_positions: list[int] = []
    in_string = False
    escape_next = False
    for i, ch in enumerate(s):
        if escape_next:
            escape_next = False
            continue
        if ch == "\\" and in_string:
            escape_next = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch in ("}", "]"):
            bracket_positions.append(i)

    # Try each prefix from longest to shortest
    for pos in reversed(bracket_positions):
        candidate = s[: pos + 1].rstrip(",").rstrip()
        repaired = _close_open_brackets(candidate)
        try:
            result = json.loads(repaired)
            if isinstance(result, dict) and result:
                return repaired
        except json.JSONDecodeError:
            continue

    # Last resort: close open brackets on the full string
    return _close_open_brackets(s.rstrip(",").rstrip())


def _parse_plot_json(raw: str) -> dict:
    """LLM出力からプロットJSONをパースする。切れていれば修復を試みる。"""
    json_str = _extract_json_str(raw)
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        repaired = _repair_json(json_str)
        return json.loads(repaired)

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from services.core.models import (
    Novel, GenerateNovelRequest, GeneratePlotRequest,
    PlotCreate, Chapter, EpisodeSummary, new_id,
)
from services.core.project_manager import (
    get_project, get_plot, save_plot,
    list_episodes, get_episode, create_episode, save_episode,
)
from services.core.storage import load_json, save_json, load_json_list, save_json_list
from services.core.ollama_client import ollama
from .generator import generate_novel, generate_plot


router = APIRouter(prefix="/api/novel", tags=["novel"])


@router.get("/{project_id}")
async def list_novels(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    episodes = list_episodes(project_id)
    result = []
    for ep in episodes:
        novel_data = load_json(project_id, f"novel_{ep.id}.json")
        result.append({
            "episode": ep.model_dump(),
            "novel": novel_data,
        })
    return result


@router.get("/{project_id}/{episode_id}")
async def get_novel(project_id: str, episode_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    data = load_json(project_id, f"novel_{episode_id}.json")
    if not data:
        raise HTTPException(404, "Novel not found")
    return data


@router.post("/{project_id}/generate")
async def generate(project_id: str, request: GenerateNovelRequest):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    try:
        novel = await generate_novel(project_id, request)
        return novel
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"Generation failed: {e}")


@router.put("/{project_id}/{episode_id}")
async def update_novel(project_id: str, episode_id: str, body: dict):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    existing = load_json(project_id, f"novel_{episode_id}.json")
    if not existing:
        raise HTTPException(404, "Novel not found")
    from services.core.models import now_iso
    updated = {**existing, **body, "updated_at": now_iso()}
    save_json(project_id, f"novel_{episode_id}.json", updated)
    return updated


@router.post("/{project_id}/generate-plot")
async def gen_plot(project_id: str, request: GeneratePlotRequest):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    try:
        raw = await generate_plot(
            project_id=project_id,
            genre=request.genre,
            world_building=request.world_building,
            main_character=request.main_character,
            theme=request.theme,
            summary=request.summary,
            num_chapters=request.num_chapters,
            episodes_per_chapter=request.episodes_per_chapter,
            model=request.model,
        )
        parsed = _parse_plot_json(raw)

        plot_data = get_plot(project_id)
        chapters = []
        for ch_data in parsed.get("chapters", []):
            episodes = [
                EpisodeSummary(
                    number=ep["number"],
                    title=ep["title"],
                    summary=ep.get("summary", ""),
                )
                for ep in ch_data.get("episodes", [])
            ]
            chapters.append(Chapter(
                number=ch_data["number"],
                title=ch_data["title"],
                summary=ch_data.get("summary", ""),
                episodes=episodes,
            ))

        pc = PlotCreate(
            title=plot_data.title if plot_data else request.summary[:20],
            genre=request.genre,
            world_building=request.world_building,
            main_character=request.main_character,
            theme=request.theme,
            summary=request.summary,
            chapters=chapters,
        )
        saved = save_plot(project_id, pc)
        return saved
    except json.JSONDecodeError as e:
        raise HTTPException(422, f"JSON parse/repair failed: {e} | raw (first 300 chars): {raw[:300]}")
    except Exception as e:
        raise HTTPException(500, f"Plot generation failed: {e}")


@router.get("/{project_id}/episodes/list")
async def list_ep(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    return list_episodes(project_id)


@router.post("/{project_id}/episodes")
async def create_ep(project_id: str, body: dict):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    from services.core.models import EpisodeCreate
    ep = create_episode(project_id, EpisodeCreate(**body))
    return ep


@router.delete("/{project_id}/{episode_id}")
async def delete_novel(project_id: str, episode_id: str):
    import os
    from pathlib import Path
    from services.core.storage import DATA_DIR
    path = DATA_DIR / "projects" / project_id / f"novel_{episode_id}.json"
    if path.exists():
        os.remove(path)
        return {"deleted": True}
    raise HTTPException(404, "Novel not found")
