import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { Project } from "../types";
import { getProjects, createProject, deleteProject } from "../api/client";
import styles from "./Home.module.css";

const EMPTY_FORM = {
  title: "",
  genre: "",
  summary: "",
  world_building: "",
  main_character: "",
  theme: "",
};

export default function Home() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");
  const nav = useNavigate();

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!form.title.trim()) return;
    setCreating(true);
    try {
      const p = await createProject(form);
      setProjects((prev) => [p, ...prev]);
      setForm(EMPTY_FORM);
      setShowForm(false);
    } catch (e) {
      setError(String(e));
    } finally {
      setCreating(false);
    }
  }

  async function handleDelete(id: string) {
    if (!confirm("このプロジェクトを削除しますか？")) return;
    await deleteProject(id);
    setProjects((prev) => prev.filter((p) => p.id !== id));
  }

  return (
    <div>
      <div className={styles.header}>
        <h1 className={styles.title}>プロジェクト一覧</h1>
        <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? "キャンセル" : "+ 新規プロジェクト"}
        </button>
      </div>

      {error && <p className="error-msg" style={{ marginBottom: 16 }}>{error}</p>}

      {showForm && (
        <form className={`card ${styles.form}`} onSubmit={handleCreate}>
          <h2 style={{ marginBottom: 16, fontSize: 18 }}>新規プロジェクト</h2>
          <div className={styles.fields}>
            <div>
              <label>タイトル *</label>
              <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="例：転生したら最強だった件" required />
            </div>
            <div>
              <label>ジャンル</label>
              <input value={form.genre} onChange={(e) => setForm({ ...form, genre: e.target.value })} placeholder="例：異世界ファンタジー" />
            </div>
            <div>
              <label>主人公</label>
              <input value={form.main_character} onChange={(e) => setForm({ ...form, main_character: e.target.value })} placeholder="例：田中太郎（25歳、元会社員）" />
            </div>
            <div>
              <label>テーマ</label>
              <input value={form.theme} onChange={(e) => setForm({ ...form, theme: e.target.value })} placeholder="例：最強チートで無双する成り上がり" />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <label>世界観・設定</label>
              <textarea value={form.world_building} onChange={(e) => setForm({ ...form, world_building: e.target.value })} placeholder="例：魔法と剣が支配する中世ファンタジー世界..." rows={3} />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <label>あらすじ</label>
              <textarea value={form.summary} onChange={(e) => setForm({ ...form, summary: e.target.value })} placeholder="例：トラックに轢かれて異世界転生。チート能力でダンジョン攻略..." rows={3} />
            </div>
          </div>
          <div className={styles.formActions}>
            <button type="submit" className="btn-primary" disabled={creating}>
              {creating ? "作成中..." : "作成する"}
            </button>
            <button type="button" className="btn-ghost" onClick={() => setShowForm(false)}>
              キャンセル
            </button>
          </div>
        </form>
      )}

      {loading ? (
        <div className="loading"><div className="spinner" />読み込み中...</div>
      ) : projects.length === 0 ? (
        <div className={styles.empty}>
          <p>プロジェクトがまだありません。</p>
          <p>「新規プロジェクト」から作品を始めましょう！</p>
        </div>
      ) : (
        <div className={styles.grid}>
          {projects.map((p) => (
            <div key={p.id} className={`card ${styles.projectCard}`}>
              <div className={styles.cardTop}>
                {p.genre && <span className="tag">{p.genre}</span>}
              </div>
              <h2 className={styles.projectTitle}>{p.title}</h2>
              {p.main_character && (
                <p className={styles.meta}>主人公：{p.main_character}</p>
              )}
              {p.summary && (
                <p className={styles.summary}>{p.summary.slice(0, 80)}{p.summary.length > 80 ? "…" : ""}</p>
              )}
              <div className={styles.cardActions}>
                <button className="btn-secondary" onClick={() => nav(`/novel/${p.id}`)}>
                  小説モード
                </button>
                <button className="btn-secondary" onClick={() => nav(`/comic/${p.id}`)}>
                  漫画モード
                </button>
                <button className="btn-danger" onClick={() => handleDelete(p.id)}>
                  削除
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
