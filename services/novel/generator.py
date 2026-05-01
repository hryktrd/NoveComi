"""Novel text generation using Ollama LLM."""
from __future__ import annotations
from typing import Optional

from services.core.models import Episode, Novel, GenerateNovelRequest, now_iso, new_id
from services.core.ollama_client import ollama, NOVEL_MODEL
from services.core.project_manager import get_episode
from services.core.storage import load_json, save_json


_SYSTEM_PROMPT = """\
You are a professional Japanese web novel (なろう系 / Narou-style) author.

CRITICAL: You MUST write ALL output exclusively in Japanese (日本語).
Do NOT use any English words in the story text. Every single sentence must be Japanese.

Writing rules (執筆ルール):
- Style: なろう系ライトノベル — readable, fast-paced, dramatic
- Use rich inner monologue for the protagonist (主人公の内心描写を豊かに)
- Use Japanese quotation marks 「」for all dialogue
- Proper paragraph breaks and spacing
- Balance narration and dialogue
- Hook the reader; end chapters on a cliffhanger

OUTPUT LANGUAGE: Japanese only. 日本語のみ。英語使用禁止。
"""


def _build_prompt(episode: Episode, style_notes: str, word_count_target: int) -> str:
    scenes_text = ""
    for scene in episode.scenes:
        scenes_text += f"\n【シーン{scene.number}】\n"
        if scene.location:
            scenes_text += f"場所：{scene.location}\n"
        if scene.time_of_day:
            scenes_text += f"時間帯：{scene.time_of_day}\n"
        if scene.characters:
            scenes_text += f"登場人物：{', '.join(scene.characters)}\n"
        if scene.description:
            scenes_text += f"状況：{scene.description}\n"
        if scene.action:
            scenes_text += f"アクション：{scene.action}\n"
        if scene.mood:
            scenes_text += f"雰囲気：{scene.mood}\n"
        if scene.direction:
            scenes_text += f"演出：{scene.direction}\n"
        if scene.dialogues:
            scenes_text += "主要な台詞：\n"
            for d in scene.dialogues:
                prefix = "（心の声）" if d.is_inner_voice else ""
                scenes_text += f"  {d.character}{prefix}：「{d.text}」\n"

    return f"""\
[LANGUAGE INSTRUCTION] Write entirely in Japanese. Do NOT write in English. 日本語のみで執筆すること。

以下のプロットをもとに、第{episode.number}話「{episode.title}」を執筆してください。

【話のあらすじ】
{episode.summary}

【スタイル指定】
{style_notes}

【目標文字数】
約{word_count_target}文字

【シーン構成】
{scenes_text}

---
上記のシーン構成に沿って、自然な流れで小説を執筆してください。
小説本文のみを出力してください（説明や前置きは不要です）。
必ず全文を日本語で書いてください。英語は一切使用しないこと。
"""


async def generate_novel(
    project_id: str,
    request: GenerateNovelRequest,
) -> Novel:
    episode = get_episode(project_id, request.episode_id)
    if not episode:
        raise ValueError(f"Episode {request.episode_id} not found")

    prompt = _build_prompt(episode, request.style_notes, request.word_count_target)
    model = request.model or NOVEL_MODEL
    text = await ollama.generate(
        prompt=prompt,
        model=model,
        system=_SYSTEM_PROMPT,
    )

    existing = load_json(project_id, f"novel_{request.episode_id}.json")
    novel = Novel(
        id=existing["id"] if existing else new_id(),
        project_id=project_id,
        episode_id=request.episode_id,
        text=text,
        model_used=model,
        created_at=existing["created_at"] if existing else now_iso(),
        updated_at=now_iso(),
    )
    save_json(project_id, f"novel_{request.episode_id}.json", novel.model_dump())
    return novel


async def generate_plot(
    project_id: str,
    genre: str,
    world_building: str,
    main_character: str,
    theme: str,
    summary: str,
    num_chapters: int = 3,
    episodes_per_chapter: int = 5,
    model: Optional[str] = None,
) -> str:
    prompt = f"""\
Create a plot outline for a Japanese web novel (なろう系小説).

IMPORTANT: Output valid JSON only. ALL text values (title, summary) MUST be written in Japanese (日本語). Do NOT use English for any titles or summaries.

[Novel Settings]
Genre (ジャンル): {genre}
World/Setting (世界観): {world_building}
Protagonist (主人公): {main_character}
Theme (テーマ): {theme}
Synopsis (あらすじ): {summary}

Output {num_chapters} chapters with {episodes_per_chapter} episodes each, using this exact JSON format:

```json
{{
  "chapters": [
    {{
      "number": 1,
      "title": "第一章のタイトル（日本語）",
      "summary": "章の概要（日本語）",
      "episodes": [
        {{
          "number": 1,
          "title": "話のタイトル（日本語）",
          "summary": "この話のあらすじ（日本語・200字程度）"
        }}
      ]
    }}
  ]
}}
```

Rules:
- ALL titles and summaries must be in Japanese
- JSON only, no other text
- タイトルとあらすじはすべて日本語で記述すること
"""
    return await ollama.generate(
        prompt=prompt,
        model=model or NOVEL_MODEL,
        options={"num_predict": 8192, "num_ctx": 8192},
    )
