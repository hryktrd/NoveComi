# NoveComi

**なろう系小説の執筆からコミカライズまでを、ローカル LLM で完全自動化する統合システム**

あらすじを入力するだけで、AI がプロット・小説本文・漫画コマ構成・画像生成プロンプトを順番に生成します。すべての処理はローカルの Ollama 上で完結し、外部 API は不要です。

---

## 機能

| 機能 | 説明 |
|------|------|
| プロジェクト管理 | 作品ごとにジャンル・世界観・主人公・テーマを管理 |
| プロット生成 | あらすじから章構成・話構成を AI が自動生成 |
| 小説執筆 | 1 話分のなろう系小説本文を生成・編集・TXT エクスポート |
| コマ構成生成 | 小説またはプロットから漫画コマ構成 JSON を生成 |
| 画像生成プロンプト | 各コマの Stable Diffusion 用プロンプトを英語・日本語で生成 |
| レイアウト出力 | 紙漫画 / Webtoon 形式のレイアウト情報を JSON で出力 |

---

## 使用モデル

| 用途 | モデル |
|------|--------|
| 小説・プロット生成 | `dolphin-llama3` |
| 画像生成プロンプト生成 | `jaahas/qwen3.5-uncensored:9b` |

いずれも Ollama 経由でローカル実行。モデルは `.env` の環境変数で変更可能です。

---

## 必要な環境

- **Docker** および **Docker Compose**（WSL 上での動作を想定）
- **Ollama**（WSL 上にインストール済みで起動中であること）
- モデルの保存先として十分なディスク容量（2 モデル合計 約 12 GB）

---

## セットアップ

### 1. モデルのインストール

WSL のターミナルで実行してください。

```bash
bash setup_models.sh
```

または手動で：

```bash
ollama pull dolphin-llama3
ollama pull jaahas/qwen3.5-uncensored:9b
```

### 2. Ollama のバインドアドレス確認

Docker コンテナから WSL 上の Ollama に接続するため、Ollama を `0.0.0.0` でリッスンさせる必要があります。

```bash
# WSL 内で実行
export OLLAMA_HOST=0.0.0.0
ollama serve
```

systemd 経由で起動している場合は `/etc/systemd/system/ollama.service` に以下を追加してください。

```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0"
```

### 3. サービス起動

Windows のターミナル（PowerShell など）から実行：

```bash
# WSL 上の Docker で起動
wsl bash -c "cd /mnt/c/Develop/novecomi && docker compose up --build -d"
```

または `Makefile` を使う場合：

```bash
make up
```

起動後にアクセス：

| サービス | URL |
|---------|-----|
| Web UI | http://localhost:5173 |
| API ドキュメント | http://localhost:8000/docs |

---

## 使い方

### 1. プロジェクト作成

トップページの「新規プロジェクト」から以下の情報を入力します。

- タイトル・ジャンル
- 世界観・設定
- 主人公のプロフィール
- テーマ・あらすじ

### 2. プロット生成（小説モード）

プロジェクトを開き「小説モード」へ移動します。

1. 「AIでプロット生成」ボタンをクリック
2. AI が章構成・話構成を日本語で自動生成します
3. 生成されたプロットは「プロット」タブで確認できます

### 3. 小説執筆

「執筆」タブに切り替えます。

1. 左サイドバーから執筆したい話を選択
2. 「小説生成」ボタンをクリック
3. 生成完了後、画面上で直接編集が可能
4. 「TXTで保存」でテキストファイルとしてエクスポート

> **スタイル指定**（サイドバー）でなろう系のタッチや一人称・三人称などを調整できます。

### 4. コミカライズ（漫画モード）

プロジェクトから「漫画モード」へ移動します。

1. 左サイドバーで対象の話を選択
2. 入力ソース（小説テキスト or プロット）とレイアウト（紙 / Webtoon）を選択
3. 「コマ構成生成」をクリック
4. 生成結果は3つのタブで確認できます
   - **コマ一覧**: 各コマの構図・台詞・効果音
   - **画像プロンプト**: Stable Diffusion 用プロンプト（英語・日本語）
   - **レイアウト**: コマ配置の座標情報 JSON
5. 「JSONで保存」でコマ構成データをエクスポート

---

## Docker 操作

```bash
# 起動
wsl bash -c "cd /mnt/c/Develop/novecomi && docker compose up -d"

# 停止
wsl bash -c "cd /mnt/c/Develop/novecomi && docker compose down"

# ログ確認
wsl bash -c "cd /mnt/c/Develop/novecomi && docker compose logs -f api"

# 再ビルドして起動
wsl bash -c "cd /mnt/c/Develop/novecomi && docker compose up --build -d"
```

`Makefile` のターゲット一覧：

```bash
make up            # ビルドして起動
make down          # 停止
make logs          # API ログ表示
make setup-models  # Ollama モデルのpull
```

---

## 環境変数

`.env.example` をコピーして `.env` を作成することで設定を変更できます。

```bash
cp .env.example .env
```

| 変数 | デフォルト値 | 説明 |
|------|-------------|------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama の接続先 |
| `OLLAMA_NOVEL_MODEL` | `dolphin-llama3` | 小説・プロット生成に使用するモデル |
| `OLLAMA_IMAGE_MODEL` | `jaahas/qwen3.5-uncensored:9b` | 画像プロンプト生成に使用するモデル |
| `DATA_DIR` | `./data` | 作品データの保存先 |
| `CORS_ORIGINS` | `http://localhost:5173` | フロントエンドの許可オリジン |

---

## API エンドポイント一覧

完全なドキュメントは起動後に http://localhost:8000/docs で確認できます。

| Method | Path | 説明 |
|--------|------|------|
| `GET` | `/api/projects` | プロジェクト一覧 |
| `POST` | `/api/projects` | プロジェクト作成 |
| `GET` | `/api/projects/{id}` | プロジェクト取得 |
| `PUT` | `/api/projects/{id}` | プロジェクト更新 |
| `DELETE` | `/api/projects/{id}` | プロジェクト削除 |
| `GET` | `/api/plot/{id}` | プロット取得 |
| `POST` | `/api/plot/{id}` | プロット保存 |
| `POST` | `/api/novel/{id}/generate-plot` | AI プロット生成 |
| `GET` | `/api/novel/{id}` | 小説一覧 |
| `POST` | `/api/novel/{id}/generate` | AI 小説生成 |
| `PUT` | `/api/novel/{id}/{ep_id}` | 小説テキスト更新 |
| `GET` | `/api/comic/{id}` | コマ構成一覧 |
| `POST` | `/api/comic/{id}/generate` | AI コマ構成生成 |
| `GET` | `/api/comic/{id}/{ep_id}/layout` | レイアウト情報取得 |
| `GET` | `/api/models` | 利用可能モデル一覧 |

---

## リポジトリ構成

```
novecomi/
├── services/               # FastAPI バックエンド
│   ├── main.py             # エントリポイント・共通ルート
│   ├── core/               # 共通ロジック
│   │   ├── models.py       # Pydantic モデル定義
│   │   ├── storage.py      # JSON ファイルストレージ
│   │   ├── ollama_client.py# Ollama HTTP クライアント
│   │   └── project_manager.py # プロジェクト・プロット CRUD
│   ├── novel/              # 小説生成サービス
│   │   ├── router.py       # /api/novel エンドポイント
│   │   └── generator.py    # プロンプト構築・LLM 呼び出し
│   └── comic/              # コミカライズサービス
│       ├── router.py       # /api/comic エンドポイント
│       ├── panel_builder.py# コマ構成生成（2フェーズ）
│       └── layout.py       # 紙 / Webtoon レイアウト計算
├── clients/web/            # Vite + React + TypeScript フロントエンド
├── schemas/                # JSON スキーマ定義
├── ollama/                 # Ollama Modelfile
├── data/                   # 作品データ（Git 管理外）
├── Makefile
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── setup_models.sh         # モデルセットアップスクリプト
```

---

## データの保存形式

作品データは `data/projects/{project_id}/` 以下に JSON ファイルとして保存されます。

```
data/projects/{id}/
├── plot.json          # プロット全体（章・話構成）
├── episodes.json      # 各話の詳細（シーン情報）
├── novel_{ep_id}.json # 話ごとの小説テキスト
└── comic_{ep_id}.json # 話ごとのコマ構成
```

将来的な SQLite / PostgreSQL への移行を考慮した設計になっています。
