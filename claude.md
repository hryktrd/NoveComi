# 小説作成＋コミカライズ統合システム

このリポジトリは、  
ローカルLLM（Ollama対応）を用いた  
- 小説作成アプリ  
- コミカライズ（小説→漫画）アプリ  

を1つのシステムとして実装します。

## 1. 目的

- なろう系小説作家が「あらすじからスタート」して、  
  - プロットを作り、  
  - そのまま小説を書く  
  - その小説（またはプロット）を1話漫画としてコマ構成＋画像生成＋レイアウトまで自動化  
- 1リポジトリに、  
  - 小説作成モード  
  - 漫画作成モード  
  の両方を実装する。

## 2. ユースケース

1. あらすじ作成  
   - ジャンル・世界観・主人公・テーマを入力して、ストーリー軸を定める。
2. プロット作成  
   - 1作品全体の「章構成」「話構成」「シーン構成」をJSONで保持。
3. 小説作成  
   - プロットから「1話分」をテキスト小説として生成し、  
     保存・編集・エクスポートする。
4. コミカライズ  
   - プロット or 小説テキストから  
     - コマ構成（シーン→コマ）  
     - 画像生成プロンプト  
     - コマ割り＋レイアウト（PDF / Webtoon風）  
   を出力する。
5. 表示・エクスポート  
   - Web UI で小説と漫画を閲覧・編集・エクスポート。

## 3. 開発環境・前提

- フロント  
  - React / Next.js または Vite + React  
  - `/novel` と `/comic` でモードを切り替える。
- バックエンド  
  - Python FastAPI（または Node/Go でも可）で REST API を提供。
- LLM 実行  
  - Ollama をローカルで起動し、  
    - `gemma4` / `qwen3.5`（規制あり）  
    - および uncensored モデル（例：`dolphin-llama3`）  
    を使う。
- 画像生成  
  - 一旦は「プロンプト出力」までを実装し、  
    - 将来 Stable Diffusion / 画像生成API に接続する拡張を想定。

## 4. リポジトリ構成（イメージ）
root/
├── claude.md # このファイル（プロジェクト全体設計）
├── requirements.md # 要件定義（このドキュメントを読む用）
├── architecture.md # アーキテクチャ設計
├── schemas/ # 共通JSONスキーマ（プロット・コマ構成など）
│ ├── plot.schema.json
│ ├── episode.schema.json
│ ├── scene.schema.json
│ └── comic_panel.schema.json
├── services/
│ ├── core/ # 共通ロジック（プロット・キャラ管理など）
│ ├── novel/ # 小説作成サービス
│ └── comic/ # コミカライズサービス
├── clients/
│ └── web/ # Web UI（React/Next.js）
├── docker-compose.yml # Ollama / FastAPI 開発コンテナ設定
├── README.md # ユーザー向けガイド
└── requirements.txt # Python依存（FastAPI など）

text

## 5. スキーマ設計（方向性）

- `schemas/plot.schema.json`  
  - 作品全体のプロット（章構成＋各話の概要）  
- `schemas/episode.schema.json`  
  - 1話分のプロット（シーン一覧）  
- `schemas/scene.schema.json`  
  - 1シーン（位置・登場人物・台詞・演出など）  
- `schemas/comic_panel.schema.json`  
  - 1コマ（コマ番号・構図・キャラ・表情・吹き出し）  

将来は、  
- JSON Schema または OpenAPI スキーマ互換で定義し、  
- LLM 出力時に「構造を保つ」ようにガイドする。

## 6. アーキテクチャ概要（簡略版）

- フロント  
  - `/` : プロジェクト一覧  
  - `/novel/:id` : 小説作成モード  
  - `/comic/:id` : コミカライズモード  
- バックエンド  
  - `/api/plot`   : プロット管理  
  - `/api/novel`  : 小説テキスト生成管理  
  - `/api/comic`  : コミカライズ（コマ構成＋プロンプト生成）管理  
- すべてを FastAPI などの統一API層で提供し、  
  - 小説作成  
  - コミカライズ  
  両方が同じプロット・作品データを共有。

## 7. 開発指針

- 1リポジトリで、  
  - 小説作成  
  - コミカライズ  
  を同時に開発していく。  
- 将来的に  
  - `services/comic/` を別OSS `novel-to-comic` として分離する可能性を残す。  
- 各層  
  - core : データ構造・ユーティリティ  
  - novel : 小説作成用ロジック  
  - comic : コミカライズ用ロジック  
  と、責務を分離して設計する。

## 8. Claude Code にやらせたい主なタスク

- 上記の構成をもとに、  
  - プロジェクトフォルダを作成し、  
  - `schemas/` にスキーマファイルを作成。  
- FastAPI / または Node/Go で、  
  - `/api/plot`  
  - `/api/novel`  
  - `/api/comic`  
  の API 雛形を作成。  
- フロント `clients/web/` を生成し、  
  - 小説作成モードとコミカライズモードの基本ルートを実装。  
- Ollama に接続するクライアント（`request` または `ollama` ライブラリ）を、  
  - `services/core/` に置いて、  
  - novel と comic が共通して使える形に。  
- 将来的な `novel-to-comic` OSS 化を見据えて、  
  - `services/comic/` のインタフェース設計を、  
    - 別リポジトリに持ち出しやすい構成に。  