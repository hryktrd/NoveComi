from __future__ import annotations
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field
import uuid


def new_id() -> str:
    return str(uuid.uuid4())


def now_iso() -> str:
    return datetime.utcnow().isoformat()


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------

class ProjectCreate(BaseModel):
    title: str
    genre: str = ""
    summary: str = ""
    world_building: str = ""
    main_character: str = ""
    theme: str = ""


class Project(ProjectCreate):
    id: str = Field(default_factory=new_id)
    created_at: str = Field(default_factory=now_iso)
    updated_at: str = Field(default_factory=now_iso)


# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

class Dialogue(BaseModel):
    character: str
    text: str
    emotion: str = ""
    is_inner_voice: bool = False


class Scene(BaseModel):
    id: str = Field(default_factory=new_id)
    number: int
    location: str = ""
    time_of_day: str = ""
    weather: str = ""
    characters: list[str] = Field(default_factory=list)
    description: str = ""
    action: str = ""
    dialogues: list[Dialogue] = Field(default_factory=list)
    direction: str = ""
    mood: str = ""
    pacing: str = "normal"


class EpisodeSummary(BaseModel):
    id: str = Field(default_factory=new_id)
    number: int
    title: str
    summary: str = ""


class Chapter(BaseModel):
    id: str = Field(default_factory=new_id)
    number: int
    title: str
    summary: str = ""
    episodes: list[EpisodeSummary] = Field(default_factory=list)


class PlotCreate(BaseModel):
    title: str
    genre: str = ""
    world_building: str = ""
    main_character: str = ""
    theme: str = ""
    summary: str = ""
    chapters: list[Chapter] = Field(default_factory=list)


class Plot(PlotCreate):
    project_id: str
    created_at: str = Field(default_factory=now_iso)
    updated_at: str = Field(default_factory=now_iso)


# ---------------------------------------------------------------------------
# Episode (full, with scenes)
# ---------------------------------------------------------------------------

class EpisodeCreate(BaseModel):
    chapter_id: str
    number: int
    title: str
    summary: str = ""
    scenes: list[Scene] = Field(default_factory=list)


class Episode(EpisodeCreate):
    id: str = Field(default_factory=new_id)
    project_id: str
    created_at: str = Field(default_factory=now_iso)
    updated_at: str = Field(default_factory=now_iso)


# ---------------------------------------------------------------------------
# Novel
# ---------------------------------------------------------------------------

class NovelCreate(BaseModel):
    episode_id: str
    text: str
    model_used: str = ""


class Novel(NovelCreate):
    id: str = Field(default_factory=new_id)
    project_id: str
    created_at: str = Field(default_factory=now_iso)
    updated_at: str = Field(default_factory=now_iso)


# ---------------------------------------------------------------------------
# Comic
# ---------------------------------------------------------------------------

class SpeechBubble(BaseModel):
    character: str
    text: str
    bubble_type: str = "speech"


class ComicPanel(BaseModel):
    id: str = Field(default_factory=new_id)
    panel_number: int
    page_number: int = 1
    composition: str = ""
    size: str = "medium"
    characters: list[str] = Field(default_factory=list)
    expressions: dict[str, str] = Field(default_factory=dict)
    background: str = ""
    action: str = ""
    speech_bubbles: list[SpeechBubble] = Field(default_factory=list)
    sound_effects: list[str] = Field(default_factory=list)
    image_prompt: str = ""
    image_prompt_ja: str = ""
    emotion: str = ""
    scene_id: str = ""


class ComicPage(BaseModel):
    page_number: int
    panels: list[ComicPanel] = Field(default_factory=list)
    layout_type: str = "paper"


class ComicCreate(BaseModel):
    episode_id: str
    pages: list[ComicPage] = Field(default_factory=list)
    layout_type: str = "paper"
    model_used: str = ""


class Comic(ComicCreate):
    id: str = Field(default_factory=new_id)
    project_id: str
    created_at: str = Field(default_factory=now_iso)
    updated_at: str = Field(default_factory=now_iso)


# ---------------------------------------------------------------------------
# LLM generation request/response
# ---------------------------------------------------------------------------

class GeneratePlotRequest(BaseModel):
    genre: str
    world_building: str
    main_character: str
    theme: str
    summary: str
    num_chapters: int = 3
    episodes_per_chapter: int = 5
    model: Optional[str] = None


class GenerateNovelRequest(BaseModel):
    episode_id: str
    style_notes: str = "なろう系、異世界ファンタジー、主人公無双"
    word_count_target: int = 3000
    model: Optional[str] = None


class GenerateComicRequest(BaseModel):
    episode_id: str
    source: str = "novel"
    layout_type: str = "paper"
    panels_per_page: int = 4
    model: Optional[str] = None


class OllamaGenerateRequest(BaseModel):
    prompt: str
    model: str
    stream: bool = False
    options: dict[str, Any] = Field(default_factory=dict)
