import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import type { Project, Plot, Episode, Novel } from "../types";
import {
  getProject, getPlot, generatePlot,
  getEpisodes, generateNovel, getNovel, updateNovel,
  getModels,
} from "../api/client";
import styles from "./NovelPage.module.css";

export default function NovelPage() {
  const { id } = useParams<{ id: string }>();
  const [project, setProject] = useState<Project | null>(null);
  const [plot, setPlot] = useState<Plot | null>(null);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [selectedEpId, setSelectedEpId] = useState<string>("");
  const [novel, setNovel] = useState<Novel | null>(null);
  const [models, setModels] = useState<string[]>([]);
  const [selectedModel, setSelectedModel] = useState("");
  const [loading, setLoading] = useState(true);
  const [genLoading, setGenLoading] = useState(false);
  const [plotGenLoading, setPlotGenLoading] = useState(false);
  const [error, setError] = useState("");
  const [editingText, setEditingText] = useState("");
  const [isEditing, setIsEditing] = useState(false);
  const [styleNotes, setStyleNotes] = useState("なろう系、異世界ファンタジー、主人公無双、一人称視点");
  const [wordCount, setWordCount] = useState(3000);
  const [activeTab, setActiveTab] = useState<"plot" | "write">("plot");

  useEffect(() => {
    if (!id) return;
    Promise.all([
      getProject(id),
      getPlot(id).catch(() => null),
      getEpisodes(id),
      getModels().catch(() => ({ models: [] })),
    ]).then(([proj, plt, eps, mdls]) => {
      setProject(proj);
      setPlot(plt);
      setEpisodes(eps);
      setModels(mdls.models);
    }).catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (selectedEpId && id) {
      getNovel(id, selectedEpId)
        .then((n) => { setNovel(n); setEditingText(n.text); })
        .catch(() => { setNovel(null); setEditingText(""); });
    }
  }, [selectedEpId, id]);

  async function handleGenPlot() {
    if (!id || !project) return;
    setPlotGenLoading(true);
    setError("");
    try {
      const newPlot = await generatePlot(id, {
        genre: project.genre,
        world_building: project.world_building,
        main_character: project.main_character,
        theme: project.theme,
        summary: project.summary,
        num_chapters: 3,
        episodes_per_chapter: 5,
        model: selectedModel || undefined,
      });
      setPlot(newPlot);
    } catch (e) {
      setError(String(e));
    } finally {
      setPlotGenLoading(false);
    }
  }

  async function handleGenNovel() {
    if (!id || !selectedEpId) return;
    setGenLoading(true);
    setError("");
    try {
      const n = await generateNovel(id, {
        episode_id: selectedEpId,
        style_notes: styleNotes,
        word_count_target: wordCount,
        model: selectedModel || undefined,
      });
      setNovel(n);
      setEditingText(n.text);
    } catch (e) {
      setError(String(e));
    } finally {
      setGenLoading(false);
    }
  }

  async function handleSaveEdit() {
    if (!id || !novel) return;
    const updated = await updateNovel(id, novel.episode_id, { text: editingText });
    setNovel(updated);
    setIsEditing(false);
  }

  async function handleExportTxt() {
    if (!novel) return;
    const ep = episodes.find((e) => e.id === selectedEpId);
    const blob = new Blob([novel.text], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${project?.title || "novel"}_${ep?.number || 1}話.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }

  if (loading) return <div className="loading"><div className="spinner" />読み込み中...</div>;
  if (!project) return <p className="error-msg">プロジェクトが見つかりません</p>;

  const allEpisodes = plot?.chapters.flatMap((ch) => ch.episodes) ?? [];

  return (
    <div className={styles.root}>
      <div className={styles.breadcrumb}>
        <Link to="/">プロジェクト</Link> › <span>{project.title}</span> › 小説モード
      </div>

      <div className={styles.tabs}>
        <button className={activeTab === "plot" ? styles.activeTab : styles.tab} onClick={() => setActiveTab("plot")}>プロット</button>
        <button className={activeTab === "write" ? styles.activeTab : styles.tab} onClick={() => setActiveTab("write")}>執筆</button>
      </div>

      {error && <p className="error-msg" style={{ marginBottom: 16 }}>{error}</p>}

      {activeTab === "plot" && (
        <div className={styles.plotTab}>
          <div className={styles.sectionHeader}>
            <h2>プロット</h2>
            <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
              {models.length > 0 && (
                <select value={selectedModel} onChange={(e) => setSelectedModel(e.target.value)} style={{ width: "auto" }}>
                  <option value="">デフォルトモデル</option>
                  {models.map((m) => <option key={m} value={m}>{m}</option>)}
                </select>
              )}
              <button className="btn-primary" onClick={handleGenPlot} disabled={plotGenLoading}>
                {plotGenLoading ? "生成中..." : "AIでプロット生成"}
              </button>
            </div>
          </div>

          {plot ? (
            <div className={styles.plotContent}>
              {plot.chapters.map((ch) => (
                <div key={ch.id} className={`card ${styles.chapter}`}>
                  <h3>第{ch.number}章：{ch.title}</h3>
                  {ch.summary && <p className={styles.chSummary}>{ch.summary}</p>}
                  <div className={styles.episodes}>
                    {ch.episodes.map((ep) => (
                      <div key={ep.id} className={styles.epItem}>
                        <span className={styles.epNum}>第{ep.number}話</span>
                        <span className={styles.epTitle}>{ep.title}</span>
                        <span className={styles.epSummary}>{ep.summary}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className={styles.noPlot}>
              <p>プロットがまだありません。</p>
              <p>「AIでプロット生成」ボタンでプロジェクト設定をもとにプロットを自動生成できます。</p>
            </div>
          )}
        </div>
      )}

      {activeTab === "write" && (
        <div className={styles.writeTab}>
          <div className={styles.sidebar}>
            <h3 className={styles.sidebarTitle}>話を選択</h3>
            {allEpisodes.length === 0 ? (
              <p style={{ color: "var(--text2)", fontSize: 13 }}>プロットを先に作成してください</p>
            ) : (
              <ul className={styles.epList}>
                {allEpisodes.map((ep) => (
                  <li
                    key={ep.id}
                    className={`${styles.epListItem} ${selectedEpId === ep.id ? styles.epSelected : ""}`}
                    onClick={() => setSelectedEpId(ep.id)}
                  >
                    第{ep.number}話<br />
                    <span style={{ fontSize: 12 }}>{ep.title}</span>
                  </li>
                ))}
              </ul>
            )}

            <div className={styles.genSettings}>
              <h3 className={styles.sidebarTitle}>生成設定</h3>
              <label>スタイル</label>
              <input value={styleNotes} onChange={(e) => setStyleNotes(e.target.value)} />
              <label>目標文字数</label>
              <input type="number" value={wordCount} onChange={(e) => setWordCount(Number(e.target.value))} min={500} max={10000} step={500} />
              {models.length > 0 && (
                <>
                  <label>モデル</label>
                  <select value={selectedModel} onChange={(e) => setSelectedModel(e.target.value)}>
                    <option value="">デフォルト</option>
                    {models.map((m) => <option key={m} value={m}>{m}</option>)}
                  </select>
                </>
              )}
            </div>
          </div>

          <div className={styles.editor}>
            {selectedEpId ? (
              <>
                <div className={styles.editorHeader}>
                  <h2>{allEpisodes.find((e) => e.id === selectedEpId)?.title || "未選択"}</h2>
                  <div style={{ display: "flex", gap: 8 }}>
                    <button className="btn-primary" onClick={handleGenNovel} disabled={genLoading}>
                      {genLoading ? "生成中…" : novel ? "再生成" : "小説生成"}
                    </button>
                    {novel && !isEditing && (
                      <>
                        <button className="btn-secondary" onClick={() => setIsEditing(true)}>編集</button>
                        <button className="btn-ghost" onClick={handleExportTxt}>TXTで保存</button>
                      </>
                    )}
                    {isEditing && (
                      <>
                        <button className="btn-primary" onClick={handleSaveEdit}>保存</button>
                        <button className="btn-ghost" onClick={() => { setIsEditing(false); setEditingText(novel?.text || ""); }}>キャンセル</button>
                      </>
                    )}
                  </div>
                </div>
                {genLoading ? (
                  <div className="loading"><div className="spinner" />小説を生成しています...</div>
                ) : novel ? (
                  isEditing ? (
                    <textarea className={styles.novelTextarea} value={editingText} onChange={(e) => setEditingText(e.target.value)} />
                  ) : (
                    <div className={styles.novelText}>{novel.text}</div>
                  )
                ) : (
                  <div className={styles.noNovel}>
                    <p>まだ小説が生成されていません。</p>
                    <p>「小説生成」ボタンで本文を自動生成できます。</p>
                  </div>
                )}
              </>
            ) : (
              <div className={styles.noNovel}>
                <p>左のリストから話を選択してください。</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
