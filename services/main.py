"""FastAPI application entry point."""
from __future__ import annotations
import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from services.core.models import (
    Project, ProjectCreate, Plot, PlotCreate, Episode, EpisodeCreate,
)
from services.core.project_manager import (
    list_projects, get_project, create_project, update_project, delete_project,
    get_plot, save_plot, list_episodes, get_episode, create_episode,
)
from services.core.ollama_client import ollama
from services.novel.router import router as novel_router
from services.comic.router import router as comic_router


CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    healthy = await ollama.health()
    if not healthy:
        print("[WARNING] Ollama is not reachable. LLM features will not work.")
    else:
        models = await ollama.list_models()
        print(f"[INFO] Ollama connected. Available models: {models}")
    yield


app = FastAPI(
    title="NoveComi API",
    description="小説作成＋コミカライズ統合システム",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(novel_router)
app.include_router(comic_router)


# ---------------------------------------------------------------------------
# Health / Ollama
# ---------------------------------------------------------------------------

@app.get("/health")
async def health():
    ollama_ok = await ollama.health()
    return {"status": "ok", "ollama": ollama_ok}


@app.get("/api/models")
async def list_models():
    try:
        models = await ollama.list_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(503, f"Ollama unreachable: {e}")


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

@app.get("/api/projects")
async def get_projects():
    return list_projects()


@app.post("/api/projects", status_code=201)
async def post_project(data: ProjectCreate):
    return create_project(data)


@app.get("/api/projects/{project_id}")
async def get_proj(project_id: str):
    p = get_project(project_id)
    if not p:
        raise HTTPException(404, "Project not found")
    return p


@app.put("/api/projects/{project_id}")
async def put_project(project_id: str, data: ProjectCreate):
    p = update_project(project_id, data)
    if not p:
        raise HTTPException(404, "Project not found")
    return p


@app.delete("/api/projects/{project_id}")
async def del_project(project_id: str):
    if not delete_project(project_id):
        raise HTTPException(404, "Project not found")
    return {"deleted": True}


# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

@app.get("/api/plot/{project_id}")
async def get_plot_route(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    plot = get_plot(project_id)
    if not plot:
        raise HTTPException(404, "Plot not found")
    return plot


@app.post("/api/plot/{project_id}", status_code=201)
async def post_plot(project_id: str, data: PlotCreate):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    return save_plot(project_id, data)


@app.put("/api/plot/{project_id}")
async def put_plot(project_id: str, data: PlotCreate):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    return save_plot(project_id, data)


# ---------------------------------------------------------------------------
# Episodes
# ---------------------------------------------------------------------------

@app.get("/api/episodes/{project_id}")
async def get_episodes(project_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    return list_episodes(project_id)


@app.post("/api/episodes/{project_id}", status_code=201)
async def post_episode(project_id: str, data: EpisodeCreate):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    return create_episode(project_id, data)


@app.get("/api/episodes/{project_id}/{episode_id}")
async def get_ep(project_id: str, episode_id: str):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    ep = get_episode(project_id, episode_id)
    if not ep:
        raise HTTPException(404, "Episode not found")
    return ep


@app.put("/api/episodes/{project_id}/{episode_id}")
async def put_episode(project_id: str, episode_id: str, data: EpisodeCreate):
    if not get_project(project_id):
        raise HTTPException(404, "Project not found")
    ep = get_episode(project_id, episode_id)
    if not ep:
        raise HTTPException(404, "Episode not found")
    from services.core.models import Episode, now_iso
    updated = Episode(
        id=episode_id,
        project_id=project_id,
        created_at=ep.created_at,
        updated_at=now_iso(),
        **data.model_dump(),
    )
    from services.core.project_manager import save_episode
    return save_episode(project_id, updated)
