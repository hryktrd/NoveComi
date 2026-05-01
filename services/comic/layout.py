"""Layout information generation for comic pages (paper / webtoon)."""
from __future__ import annotations
from typing import Any

from services.core.models import Comic, ComicPage, ComicPanel


# ---------------------------------------------------------------------------
# Paper layout (for PDF / print)
# ---------------------------------------------------------------------------

_PAPER_GRID_TEMPLATES = {
    1: [(0, 0, 1, 1)],
    2: [(0, 0, 0.5, 1), (0.5, 0, 1, 1)],
    3: [(0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5), (0, 0.5, 1, 1)],
    4: [(0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5), (0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1)],
    5: [(0, 0, 1, 0.4), (0, 0.4, 0.33, 0.7), (0.33, 0.4, 0.66, 0.7), (0.66, 0.4, 1, 0.7), (0, 0.7, 1, 1)],
    6: [(0, 0, 0.5, 0.33), (0.5, 0, 1, 0.33), (0, 0.33, 0.5, 0.66), (0.5, 0.33, 1, 0.66), (0, 0.66, 0.5, 1), (0.5, 0.66, 1, 1)],
}

PAGE_W_MM = 182
PAGE_H_MM = 257
MARGIN_MM = 10


def paper_layout(comic: Comic) -> dict[str, Any]:
    pages_layout = []
    for page in comic.pages:
        n = len(page.panels)
        template = _PAPER_GRID_TEMPLATES.get(n, _PAPER_GRID_TEMPLATES[4])
        cells = []
        inner_w = PAGE_W_MM - 2 * MARGIN_MM
        inner_h = PAGE_H_MM - 2 * MARGIN_MM
        for i, panel in enumerate(page.panels):
            x1, y1, x2, y2 = template[i % len(template)]
            cells.append({
                "panel_number": panel.panel_number,
                "x_mm": MARGIN_MM + x1 * inner_w,
                "y_mm": MARGIN_MM + y1 * inner_h,
                "width_mm": (x2 - x1) * inner_w,
                "height_mm": (y2 - y1) * inner_h,
                "image_prompt": panel.image_prompt,
                "image_prompt_ja": panel.image_prompt_ja,
                "speech_bubbles": [sb.model_dump() for sb in panel.speech_bubbles],
                "sound_effects": panel.sound_effects,
            })
        pages_layout.append({
            "page_number": page.page_number,
            "width_mm": PAGE_W_MM,
            "height_mm": PAGE_H_MM,
            "cells": cells,
        })
    return {
        "layout_type": "paper",
        "episode_id": comic.episode_id,
        "pages": pages_layout,
    }


# ---------------------------------------------------------------------------
# Webtoon layout (vertical scroll)
# ---------------------------------------------------------------------------

WEBTOON_W_PX = 800
PANEL_H_PX = 600
GAP_PX = 20


def webtoon_layout(comic: Comic) -> dict[str, Any]:
    strips = []
    y_offset = 0
    for page in comic.pages:
        for panel in page.panels:
            strips.append({
                "panel_number": panel.panel_number,
                "x_px": 0,
                "y_px": y_offset,
                "width_px": WEBTOON_W_PX,
                "height_px": PANEL_H_PX,
                "image_prompt": panel.image_prompt,
                "image_prompt_ja": panel.image_prompt_ja,
                "speech_bubbles": [sb.model_dump() for sb in panel.speech_bubbles],
                "sound_effects": panel.sound_effects,
                "composition": panel.composition,
                "emotion": panel.emotion,
            })
            y_offset += PANEL_H_PX + GAP_PX

    return {
        "layout_type": "webtoon",
        "episode_id": comic.episode_id,
        "total_width_px": WEBTOON_W_PX,
        "total_height_px": y_offset,
        "strips": strips,
    }


def build_layout(comic: Comic) -> dict[str, Any]:
    if comic.layout_type == "webtoon":
        return webtoon_layout(comic)
    return paper_layout(comic)
