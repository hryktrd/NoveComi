import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import type { Project, Plot, Comic } from "../types";
import {
  getProject, getPlot,
  generateComic, getComic, getLayout, getModels,
} from "../api/client";
import styles from "./ComicPage.module.css";

export default function ComicPage() {
  const { id } = useParams<{ id: string }>();
  const [project, setProject] = useState<Project | null>(null);
  const [plot, setPlot] = useState<Plot | null>(null);
  const [selectedEpId, setSelectedEpId] = useState("");
  const [comic, setComic] = useState<Comic | null>(null);
  const [layout, setLayout] = useState<object | null>(null);
  const [models, setModels] = useState<string[]>([]);
  const [selectedModel, setSelectedModel] = useState("");
  const [source, setSource] = useState<"novel" | "plot">("novel");
  const [layoutType, setLayoutType] = useState<"paper" | "webtoon">("paper");
  const [panelsPerPage, setPanelsPerPage] = useState(4);
  const [loading, setLoading] = useState(true);
  const [genLoading, setGenLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeView, setActiveView] = useState<"panels" | "layout" | "prompts">("panels");

  useEffect(() => {
    if (!id) return;
    Promise.all([
      getProject(id),
      getPlot(id).catch(() => null),
      getModels().catch(() => ({ models: [] })),
    ]).then(([proj, plt, mdls]) => {
      setProject(proj);
      setPlot(plt);
      setModels(mdls.models);
    }).catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (selectedEpId && id) {
      getComic(id, selectedEpId)
        .then(setComic)
        .catch(() => setComic(null));
    }
  }, [selectedEpId, id]);

  async function handleGenerate() {
    if (!id || !selectedEpId) return;
    setGenLoading(true);
    setError("");
    try {
      const c = await generateComic(id, {
        episode_id: selectedEpId,
        source,
        layout_type: layoutType,
        panels_per_page: panelsPerPage,
        model: selectedModel || undefined,
      });
      setComic(c);
    } catch (e) {
      setError(String(e));
    } finally {
      setGenLoading(false);
    }
  }

  async function handleShowLayout() {
    if (!id || !selectedEpId) return;
    try {
      const l = await getLayout(id, selectedEpId, layoutType);
      setLayout(l);
      setActiveView("layout");
    } catch (e) {
      setError(String(e));
    }
  }

  async function handleExportJson() {
    if (!comic) return;
    const ep = allEpisodes.find((e) => e.id === selectedEpId);
    const blob = new Blob([JSON.stringify(comic, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${project?.title || "comic"}_${ep?.number || 1}話_コマ構成.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  if (loading) return <div className="loading"><div className="spinner" />読み込み中...</div>;
  if (!project) return <p className="error-msg">プロジェクトが見つかりません</p>;

  const allEpisodes = plot?.chapters.flatMap((ch) => ch.episodes) ?? [];
  const allPanels = comic?.pages.flatMap((p) => p.panels) ?? [];

  return (
    <div className={styles.root}>
      <div className={styles.breadcrumb}>
        <Link to="/">プロジェクト</Link> › <span>{project.title}</span> › 漫画モード
      </div>

      {error && <p className="error-msg" style={{ marginBottom: 16 }}>{error}</p>}

      <div className={styles.layout}>
        <aside className={styles.sidebar}>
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
            <label>入力ソース</label>
            <select value={source} onChange={(e) => setSource(e.target.value as "novel" | "plot")}>
              <option value="novel">小説テキスト</option>
              <option value="plot">プロット</option>
            </select>
            <label>レイアウト</label>
            <select value={layoutType} onChange={(e) => setLayoutType(e.target.value as "paper" | "webtoon")}>
              <option value="paper">紙漫画</option>
              <option value="webtoon">Webtoon</option>
            </select>
            <label>1ページのコマ数</label>
            <input type="number" value={panelsPerPage} onChange={(e) => setPanelsPerPage(Number(e.target.value))} min={1} max={9} />
            {models.length > 0 && (
              <>
                <label>モデル</label>
                <select value={selectedModel} onChange={(e) => setSelectedModel(e.target.value)}>
                  <option value="">デフォルト</option>
                  {models.map((m) => <option key={m} value={m}>{m}</option>)}
                </select>
              </>
            )}
            <button className="btn-primary" onClick={handleGenerate} disabled={genLoading || !selectedEpId} style={{ marginTop: 8 }}>
              {genLoading ? "生成中..." : comic ? "再生成" : "コマ構成生成"}
            </button>
          </div>
        </aside>

        <div className={styles.main}>
          {selectedEpId ? (
            <>
              <div className={styles.mainHeader}>
                <h2>{allEpisodes.find((e) => e.id === selectedEpId)?.title || ""}</h2>
                {comic && (
                  <div style={{ display: "flex", gap: 8 }}>
                    <button className="btn-ghost" onClick={handleShowLayout}>レイアウト確認</button>
                    <button className="btn-ghost" onClick={handleExportJson}>JSONで保存</button>
                  </div>
                )}
              </div>

              {comic && (
                <div className={styles.viewTabs}>
                  <button className={activeView === "panels" ? styles.activeVTab : styles.vTab} onClick={() => setActiveView("panels")}>コマ一覧</button>
                  <button className={activeView === "prompts" ? styles.activeVTab : styles.vTab} onClick={() => setActiveView("prompts")}>画像プロンプト</button>
                  {!!layout && <button className={activeView === "layout" ? styles.activeVTab : styles.vTab} onClick={() => setActiveView("layout")}>レイアウト</button>}
                </div>
              )}

              {genLoading ? (
                <div className="loading"><div className="spinner" />コマ構成を生成しています...</div>
              ) : comic ? (
                <>
                  {activeView === "panels" && (
                    <div className={styles.panelGrid}>
                      {allPanels.map((panel) => (
                        <div key={panel.id} className={`card ${styles.panelCard}`}>
                          <div className={styles.panelHeader}>
                            <span className={styles.panelNum}>P{panel.page_number}-{panel.panel_number}</span>
                            <span className="tag">{panel.size}</span>
                            {panel.emotion && <span className={styles.emotion}>{panel.emotion}</span>}
                          </div>
                          <p className={styles.composition}>{panel.composition}</p>
                          {panel.characters.length > 0 && (
                            <p className={styles.panelMeta}>キャラ: {panel.characters.join("、")}</p>
                          )}
                          {panel.background && (
                            <p className={styles.panelMeta}>背景: {panel.background}</p>
                          )}
                          {panel.action && (
                            <p className={styles.panelMeta}>アクション: {panel.action}</p>
                          )}
                          {panel.speech_bubbles.length > 0 && (
                            <div className={styles.bubbles}>
                              {panel.speech_bubbles.map((sb, i) => (
                                <div key={i} className={styles.bubble}>
                                  <span className={styles.bubbleChar}>{sb.character}</span>
                                  <span className={`tag ${styles.bubbleType}`}>{sb.bubble_type}</span>
                                  <span className={styles.bubbleText}>「{sb.text}」</span>
                                </div>
                              ))}
                            </div>
                          )}
                          {panel.sound_effects.length > 0 && (
                            <p className={styles.sfx}>{panel.sound_effects.join("　")}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}

                  {activeView === "prompts" && (
                    <div className={styles.promptList}>
                      {allPanels.map((panel) => (
                        <div key={panel.id} className={`card ${styles.promptCard}`}>
                          <div className={styles.panelHeader}>
                            <span className={styles.panelNum}>P{panel.page_number}-{panel.panel_number}</span>
                            <span style={{ fontSize: 13, color: "var(--text2)" }}>{panel.composition}</span>
                          </div>
                          <div className={styles.promptBlock}>
                            <label>English prompt</label>
                            <p className={styles.promptText}>{panel.image_prompt || "（未生成）"}</p>
                          </div>
                          <div className={styles.promptBlock}>
                            <label>日本語プロンプト</label>
                            <p className={styles.promptText}>{panel.image_prompt_ja || "（未生成）"}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {activeView === "layout" && layout && (
                    <div className={`card ${styles.layoutView}`}>
                      <pre className={styles.layoutJson}>{JSON.stringify(layout, null, 2)}</pre>
                    </div>
                  )}
                </>
              ) : (
                <div className={styles.noComic}>
                  <p>まだコマ構成が生成されていません。</p>
                  <p>左の設定で「コマ構成生成」を実行してください。</p>
                </div>
              )}
            </>
          ) : (
            <div className={styles.noComic}>
              <p>左のリストから話を選択してください。</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
