"""Comic panel structure builder using Ollama LLM.

Two-phase generation:
  Phase 1 (dolphin-llama3)        : panel structure (composition, characters, dialogues…)
  Phase 2 (dolphin-mixtral-8x7b)  : image generation prompts (English + Japanese)
"""
from __future__ import annotations
import json
import re
from typing import Optional

from services.core.models import (
    Episode, Comic, ComicPage, ComicPanel, SpeechBubble,
    GenerateComicRequest, new_id, now_iso,
)
from services.core.ollama_client import ollama, NOVEL_MODEL, IMAGE_MODEL
from services.core.project_manager import get_episode
from services.core.storage import load_json, save_json


_STRUCTURE_SYSTEM = """\
You are a professional manga editor creating panel layouts from Japanese novels or plots.

CRITICAL: Output valid JSON only. No explanation text.
All descriptive fields (composition, background, action, emotion, dialogue text) MUST be in Japanese (日本語).
Do NOT use English for any Japanese story content fields.
日本語のコンテンツはすべて日本語で記述すること。
"""

_IMAGE_PROMPT_SYSTEM = """\
You are an expert Stable Diffusion prompt writer specializing in manga and anime illustrations.
Generate vivid, detailed image prompts for each manga panel.
Output JSON only. No explanations.
"""


# ---------------------------------------------------------------------------
# Phase 1: panel structure
# ---------------------------------------------------------------------------

def _build_structure_prompt(
    episode: Episode,
    novel_text: Optional[str],
    panels_per_page: int,
    layout_type: str,
) -> str:
    source = novel_text[:3000] if novel_text else (
        f"エピソード：{episode.title}\nあらすじ：{episode.summary}\n\nシーン：\n"
        + "\n".join(f"・シーン{s.number}：{s.description}" for s in episode.scenes)
    )

    return f"""\
以下のテキストを漫画化してください。

【入力テキスト】
{source}

【設定】
- レイアウト：{"紙漫画（見開き）" if layout_type == "paper" else "Webtoon（縦スクロール）"}
- 1ページあたりのコマ数：{panels_per_page}コマ前後

【出力形式】
```json
{{
  "pages": [
    {{
      "page_number": 1,
      "panels": [
        {{
          "panel_number": 1,
          "composition": "構図（例：水平ショット、クローズアップ、俯瞰）",
          "size": "medium",
          "characters": ["キャラ名"],
          "expressions": {{"キャラ名": "表情"}},
          "background": "背景の説明",
          "action": "このコマのアクション",
          "speech_bubbles": [
            {{"character": "キャラ名", "text": "台詞", "bubble_type": "speech"}}
          ],
          "sound_effects": ["効果音"],
          "emotion": "コマの感情トーン"
        }}
      ]
    }}
  ]
}}
```

JSONのみを出力してください。
"""


# ---------------------------------------------------------------------------
# Phase 2: image prompts
# ---------------------------------------------------------------------------

def _build_image_prompt_prompt(panels: list[ComicPanel]) -> str:
    descs = "\n".join(
        f'Panel {p.panel_number}: composition="{p.composition}", '
        f'characters={p.characters}, expressions={p.expressions}, '
        f'background="{p.background}", action="{p.action}", emotion="{p.emotion}"'
        for p in panels
    )

    return f"""\
Generate Stable Diffusion image prompts for these manga panels.

{descs}

Rules:
- English prompt: anime style, highly detailed, masterpiece quality. Include characters, pose, expression, background, lighting, art style.
- Japanese prompt: 同じ内容を日本語で。アニメスタイル、高品質。

Output JSON only:
```json
[
  {{
    "panel_number": 1,
    "image_prompt": "1girl, silver hair, surprised expression, fantasy forest background, dynamic pose, anime style, highly detailed, masterpiece",
    "image_prompt_ja": "1人の少女、銀髪、驚いた表情、ファンタジーの森の背景、ダイナミックなポーズ、アニメスタイル、高品質"
  }}
]
```
"""


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def _extract_json(raw: str) -> str:
    match = re.search(r"```json\s*(.*?)\s*```", raw, re.DOTALL)
    text = match.group(1) if match else raw.strip()
    return re.sub(r",\s*([}\]])", r"\1", text)


# ---------------------------------------------------------------------------
# Build Comic model from parsed structure JSON
# ---------------------------------------------------------------------------

def _build_comic(
    project_id: str,
    episode_id: str,
    parsed: dict,
    layout_type: str,
    panel_model: str,
) -> Comic:
    pages = []
    panel_counter = 1
    for pg_data in parsed.get("pages", []):
        panels = []
        for p_data in pg_data.get("panels", []):
            speech_bubbles = [SpeechBubble(**sb) for sb in p_data.get("speech_bubbles", [])]
            panel = ComicPanel(
                id=new_id(),
                panel_number=p_data.get("panel_number", panel_counter),
                page_number=pg_data.get("page_number", 1),
                composition=p_data.get("composition", ""),
                size=p_data.get("size", "medium"),
                characters=p_data.get("characters", []),
                expressions=p_data.get("expressions", {}),
                background=p_data.get("background", ""),
                action=p_data.get("action", ""),
                speech_bubbles=speech_bubbles,
                sound_effects=p_data.get("sound_effects", []),
                emotion=p_data.get("emotion", ""),
            )
            panels.append(panel)
            panel_counter += 1
        pages.append(ComicPage(
            page_number=pg_data.get("page_number", len(pages) + 1),
            panels=panels,
            layout_type=layout_type,
        ))

    return Comic(
        id=new_id(),
        project_id=project_id,
        episode_id=episode_id,
        pages=pages,
        layout_type=layout_type,
        model_used=panel_model,
        created_at=now_iso(),
        updated_at=now_iso(),
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def generate_comic(
    project_id: str,
    request: GenerateComicRequest,
) -> Comic:
    episode = get_episode(project_id, request.episode_id)
    if not episode:
        raise ValueError(f"Episode {request.episode_id} not found")

    novel_text: Optional[str] = None
    if request.source == "novel":
        novel_data = load_json(project_id, f"novel_{request.episode_id}.json")
        if novel_data:
            novel_text = novel_data.get("text")

    panel_model = request.model or NOVEL_MODEL
    image_model = IMAGE_MODEL

    # --- Phase 1: panel structure (dolphin-llama3) ---
    structure_prompt = _build_structure_prompt(
        episode=episode,
        novel_text=novel_text,
        panels_per_page=request.panels_per_page,
        layout_type=request.layout_type,
    )
    raw_structure = await ollama.generate(
        prompt=structure_prompt,
        model=panel_model,
        system=_STRUCTURE_SYSTEM,
    )
    try:
        parsed = json.loads(_extract_json(raw_structure))
    except json.JSONDecodeError as e:
        raise ValueError(f"Phase 1 JSON parse error: {e}\n---\n{raw_structure[:500]}")

    comic = _build_comic(
        project_id=project_id,
        episode_id=request.episode_id,
        parsed=parsed,
        layout_type=request.layout_type,
        panel_model=panel_model,
    )

    # --- Phase 2: image prompts (dolphin-mixtral-8x7b) ---
    all_panels = [p for page in comic.pages for p in page.panels]
    if all_panels:
        image_prompt_raw = await ollama.generate(
            prompt=_build_image_prompt_prompt(all_panels),
            model=image_model,
            system=_IMAGE_PROMPT_SYSTEM,
        )
        try:
            prompts: list[dict] = json.loads(_extract_json(image_prompt_raw))
            prompt_map = {item["panel_number"]: item for item in prompts}
            for panel in all_panels:
                entry = prompt_map.get(panel.panel_number, {})
                panel.image_prompt = entry.get("image_prompt", "")
                panel.image_prompt_ja = entry.get("image_prompt_ja", "")
        except (json.JSONDecodeError, KeyError):
            pass  # image prompts are best-effort; don't fail the whole comic

    # preserve id/created_at on re-generation
    existing = load_json(project_id, f"comic_{request.episode_id}.json")
    if existing:
        comic.id = existing["id"]
        comic.created_at = existing["created_at"]

    save_json(project_id, f"comic_{request.episode_id}.json", comic.model_dump())
    return comic
