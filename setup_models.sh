#!/bin/bash
# WSL 上で実行: bash setup_models.sh
set -e

echo "=== NoveComi: Ollama モデルセットアップ ==="

echo "[1/2] 小説生成モデル: dolphin-llama3"
ollama pull dolphin-llama3

echo "[2/2] 画像プロンプト生成モデル: jaahas/qwen3.5-uncensored:9b"
echo "      (Qwen3.5-9B-Uncensored HauhauCS 系 uncensored モデル)"
ollama pull jaahas/qwen3.5-uncensored:9b

echo ""
echo "=== セットアップ完了 ==="
ollama list
