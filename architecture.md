# アーキテクチャ（小説作成＋コミカライズ統合システム）

## 1. 全体構成

- 1リポジトリ mono モノリポ  
  - 小説作成サービス  
  - コミカライズサービス  
  - 共通データ・スキーマ  
- 開発期間中は、1サービスとして運用。  
- 将来、コミカライズ部分を別OSS（`novel-to-comic`）として分離する方向性。

---

## 2. レイヤー設計

### 2.1 フロント層（clients/web）

- 技術スタック  
  - React / Next.js または Vite + React  
- ルーティング  
  - `/`              : プロジェクト一覧  
  - `/novel/:id`     : 小説作成モード  
  - `/comic/:id`     : コミカライズモード  
- 特徴  
  - 1作品のIDを共有して、  
    - 小説と漫画を同じプロジェクトとして扱う。

### 2.2 バックエンド層（services/）

#### 2.2.1 共通層（services/core）

- プロット管理  
  - 作品・プロット・シーン構造をJSONでシリアライズ・デシリアライズ。  
- ユーティリティ  
  - プロット操作ヘルパー（例：章・話・シーンの追加・編集・削除）。
- LLM 接続モジュール  
  - Ollama に接続するクライアント（`gemma4` / `qwen3.5` など）。

#### 2.2.2 小説作成サービス（services/novel）

- 機能  
  - 1話分のプロットから、  
    - なろう系小説テキストを生成。  
  - 生成結果を  
    - メタ情報（JSON）  
    - と、  
    - テキスト本体  
    で保存。  
- LLM 呼び出し  
  - Ollama に接続し、  
    - gemma4 / qwen3.5（規制あり）で生成。

#### 2.2.3 コミカライズサービス（services/comic）

- 機能  
  - 入力：  
    - 1話分のプロット JSON  
    - または 1話分の小説テキスト  
  - 出力：  
    - コマ構成 JSON（`comic_panel.json`）  
    - 画像生成用プロンプト集合  
    - コマ割り＋レイアウト情報  
- レイアウト出力  
  - 紙漫画用PDFテンプレート情報を生成  
  - Webtoon風縦スクロールHTML / PNG構造情報を生成  
- 画像生成  
  - 一旦は「プロンプト出力」にとどめるが、  
    - 将来 API 接続する拡張を考慮した構造。

### 2.3 データ層（data/ または DB 将来）

- 初期  
  - 作品ごとにディレクトリを持ち、  
    - `/data/projects/:id`  
    - 以下に  
      - `plot.json`  
      - `novel.json`  
      - `comic.json`  
    を保存。  
- 将来  
  - SQLite / PostgreSQL に移行し、  
    - 作品・プロット・小説・漫画レイアウトを一元管理。

---

## 3. 技術スタック（方向性）

- フロント  
  - React（TypeScript / JavaScript）  
  - Next.js または Vite  
- バックエンド  
  - Python FastAPI（または Node/Go）  
- LLM 接続  
  - Ollama（ローカル）  
- 画像生成（将来的）  
  - Stable Diffusion / 画像生成API 連携。

---

## 4. 拡張設計（将来的）

- `services/comic/` を  
  - 別リポジトリ `novel-to-comic` としてOSS化  
- 本リポジトリは  
  - そのパッケージを `pip install novel-to-comic` または `npm install novel-to-comic` する形に変更。  
- 他の小説ジェネレータからも  
  - `novel-to-comic` を利用可能にする設計。