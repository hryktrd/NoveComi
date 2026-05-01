export interface Project {
  id: string;
  title: string;
  genre: string;
  summary: string;
  world_building: string;
  main_character: string;
  theme: string;
  created_at: string;
  updated_at: string;
}

export interface Dialogue {
  character: string;
  text: string;
  emotion: string;
  is_inner_voice: boolean;
}

export interface Scene {
  id: string;
  number: number;
  location: string;
  time_of_day: string;
  weather: string;
  characters: string[];
  description: string;
  action: string;
  dialogues: Dialogue[];
  direction: string;
  mood: string;
  pacing: string;
}

export interface EpisodeSummary {
  id: string;
  number: number;
  title: string;
  summary: string;
}

export interface Chapter {
  id: string;
  number: number;
  title: string;
  summary: string;
  episodes: EpisodeSummary[];
}

export interface Plot {
  project_id: string;
  title: string;
  genre: string;
  world_building: string;
  main_character: string;
  theme: string;
  summary: string;
  chapters: Chapter[];
  created_at: string;
  updated_at: string;
}

export interface Episode {
  id: string;
  project_id: string;
  chapter_id: string;
  number: number;
  title: string;
  summary: string;
  scenes: Scene[];
  created_at: string;
  updated_at: string;
}

export interface Novel {
  id: string;
  project_id: string;
  episode_id: string;
  text: string;
  model_used: string;
  created_at: string;
  updated_at: string;
}

export interface SpeechBubble {
  character: string;
  text: string;
  bubble_type: string;
}

export interface ComicPanel {
  id: string;
  panel_number: number;
  page_number: number;
  composition: string;
  size: string;
  characters: string[];
  expressions: Record<string, string>;
  background: string;
  action: string;
  speech_bubbles: SpeechBubble[];
  sound_effects: string[];
  image_prompt: string;
  image_prompt_ja: string;
  emotion: string;
  scene_id: string;
}

export interface ComicPage {
  page_number: number;
  panels: ComicPanel[];
  layout_type: string;
}

export interface Comic {
  id: string;
  project_id: string;
  episode_id: string;
  pages: ComicPage[];
  layout_type: string;
  model_used: string;
  created_at: string;
  updated_at: string;
}

export interface GeneratePlotRequest {
  genre: string;
  world_building: string;
  main_character: string;
  theme: string;
  summary: string;
  num_chapters: number;
  episodes_per_chapter: number;
  model?: string;
}

export interface GenerateNovelRequest {
  episode_id: string;
  style_notes: string;
  word_count_target: number;
  model?: string;
}

export interface GenerateComicRequest {
  episode_id: string;
  source: "novel" | "plot";
  layout_type: "paper" | "webtoon";
  panels_per_page: number;
  model?: string;
}
