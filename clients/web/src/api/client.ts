import type {
  Project,
  Plot,
  Episode,
  Novel,
  Comic,
  GeneratePlotRequest,
  GenerateNovelRequest,
  GenerateComicRequest,
} from "../types";

const BASE = "/api";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`${res.status} ${err}`);
  }
  return res.json();
}

// Projects
export const getProjects = () => req<Project[]>("/projects");
export const getProject = (id: string) => req<Project>(`/projects/${id}`);
export const createProject = (data: Omit<Project, "id" | "created_at" | "updated_at">) =>
  req<Project>("/projects", { method: "POST", body: JSON.stringify(data) });
export const updateProject = (id: string, data: Omit<Project, "id" | "created_at" | "updated_at">) =>
  req<Project>(`/projects/${id}`, { method: "PUT", body: JSON.stringify(data) });
export const deleteProject = (id: string) =>
  req<{ deleted: boolean }>(`/projects/${id}`, { method: "DELETE" });

// Plot
export const getPlot = (projectId: string) => req<Plot>(`/plot/${projectId}`);
export const savePlot = (projectId: string, data: Omit<Plot, "project_id" | "created_at" | "updated_at">) =>
  req<Plot>(`/plot/${projectId}`, { method: "POST", body: JSON.stringify(data) });
export const generatePlot = (projectId: string, data: GeneratePlotRequest) =>
  req<Plot>(`/novel/${projectId}/generate-plot`, { method: "POST", body: JSON.stringify(data) });

// Episodes
export const getEpisodes = (projectId: string) => req<Episode[]>(`/episodes/${projectId}`);
export const getEpisode = (projectId: string, episodeId: string) =>
  req<Episode>(`/episodes/${projectId}/${episodeId}`);
export const createEpisode = (projectId: string, data: Omit<Episode, "id" | "project_id" | "created_at" | "updated_at">) =>
  req<Episode>(`/episodes/${projectId}`, { method: "POST", body: JSON.stringify(data) });

// Novel
export const getNovels = (projectId: string) =>
  req<{ episode: Episode; novel: Novel | null }[]>(`/novel/${projectId}`);
export const getNovel = (projectId: string, episodeId: string) =>
  req<Novel>(`/novel/${projectId}/${episodeId}`);
export const generateNovel = (projectId: string, data: GenerateNovelRequest) =>
  req<Novel>(`/novel/${projectId}/generate`, { method: "POST", body: JSON.stringify(data) });
export const updateNovel = (projectId: string, episodeId: string, data: Partial<Novel>) =>
  req<Novel>(`/novel/${projectId}/${episodeId}`, { method: "PUT", body: JSON.stringify(data) });

// Comic
export const getComics = (projectId: string) =>
  req<{ episode: Episode; comic: Comic | null }[]>(`/comic/${projectId}`);
export const getComic = (projectId: string, episodeId: string) =>
  req<Comic>(`/comic/${projectId}/${episodeId}`);
export const generateComic = (projectId: string, data: GenerateComicRequest) =>
  req<Comic>(`/comic/${projectId}/generate`, { method: "POST", body: JSON.stringify(data) });
export const getLayout = (projectId: string, episodeId: string, layoutType: string) =>
  req<object>(`/comic/${projectId}/${episodeId}/layout?layout_type=${layoutType}`);

// Models
export const getModels = () => req<{ models: string[] }>("/models");
