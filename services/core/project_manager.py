"""CRUD operations for projects and plots."""
from __future__ import annotations
from datetime import datetime
from typing import Optional

from .models import (
    Project, ProjectCreate,
    Plot, PlotCreate,
    Episode, EpisodeCreate,
    now_iso,
)
from .storage import (
    load_projects, save_projects,
    load_json, save_json,
    load_json_list, save_json_list,
    delete_project_dir,
)


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

def list_projects() -> list[Project]:
    return [Project(**p) for p in load_projects()]


def get_project(project_id: str) -> Optional[Project]:
    for p in load_projects():
        if p["id"] == project_id:
            return Project(**p)
    return None


def create_project(data: ProjectCreate) -> Project:
    project = Project(**data.model_dump())
    projects = load_projects()
    projects.append(project.model_dump())
    save_projects(projects)
    return project


def update_project(project_id: str, data: ProjectCreate) -> Optional[Project]:
    projects = load_projects()
    for i, p in enumerate(projects):
        if p["id"] == project_id:
            updated = {**p, **data.model_dump(), "updated_at": now_iso()}
            projects[i] = updated
            save_projects(projects)
            return Project(**updated)
    return None


def delete_project(project_id: str) -> bool:
    projects = load_projects()
    filtered = [p for p in projects if p["id"] != project_id]
    if len(filtered) == len(projects):
        return False
    save_projects(filtered)
    delete_project_dir(project_id)
    return True


# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

def get_plot(project_id: str) -> Optional[Plot]:
    data = load_json(project_id, "plot.json")
    if not data:
        return None
    plot = Plot(**data)
    _sync_episodes_from_plot(project_id, plot)
    return plot


def save_plot(project_id: str, data: PlotCreate) -> Plot:
    existing = load_json(project_id, "plot.json")
    plot = Plot(
        project_id=project_id,
        created_at=existing["created_at"] if existing else now_iso(),
        updated_at=now_iso(),
        **data.model_dump(),
    )
    save_json(project_id, "plot.json", plot.model_dump())
    _sync_episodes_from_plot(project_id, plot)
    return plot


def _sync_episodes_from_plot(project_id: str, plot: Plot) -> None:
    """プロットの EpisodeSummary を episodes.json に同期する。
    既存エピソード（シーンあり）は上書きしない。"""
    existing = {e["id"]: e for e in load_json_list(project_id, "episodes.json")}
    result = list(existing.values())

    for chapter in plot.chapters:
        for ep_summary in chapter.episodes:
            if ep_summary.id not in existing:
                episode = Episode(
                    id=ep_summary.id,
                    project_id=project_id,
                    chapter_id=chapter.id,
                    number=ep_summary.number,
                    title=ep_summary.title,
                    summary=ep_summary.summary,
                    scenes=[],
                )
                result.append(episode.model_dump())

    save_json_list(project_id, "episodes.json", result)


# ---------------------------------------------------------------------------
# Episodes
# ---------------------------------------------------------------------------

def list_episodes(project_id: str) -> list[Episode]:
    return [Episode(**e) for e in load_json_list(project_id, "episodes.json")]


def get_episode(project_id: str, episode_id: str) -> Optional[Episode]:
    for e in load_json_list(project_id, "episodes.json"):
        if e["id"] == episode_id:
            return Episode(**e)
    return None


def save_episode(project_id: str, episode: Episode) -> Episode:
    episodes = load_json_list(project_id, "episodes.json")
    for i, e in enumerate(episodes):
        if e["id"] == episode.id:
            episodes[i] = episode.model_dump()
            save_json_list(project_id, "episodes.json", episodes)
            return episode
    episodes.append(episode.model_dump())
    save_json_list(project_id, "episodes.json", episodes)
    return episode


def create_episode(project_id: str, data: EpisodeCreate) -> Episode:
    episode = Episode(project_id=project_id, **data.model_dump())
    episodes = load_json_list(project_id, "episodes.json")
    episodes.append(episode.model_dump())
    save_json_list(project_id, "episodes.json", episodes)
    return episode
