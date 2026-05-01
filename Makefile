.PHONY: pull-models setup-models up down logs restart dev-api dev-web

PROJ_WSL := /mnt/c/Develop/novecomi

# -------------------------------------------------------------------
# モデルセットアップ（WSL上のOllamaへ）
# -------------------------------------------------------------------

## 小説生成: dolphin-llama3
## 画像プロンプト生成: jaahas/qwen3.5-uncensored:9b
pull-models:
	wsl ollama pull dolphin-llama3
	wsl ollama pull jaahas/qwen3.5-uncensored:9b

setup-models: pull-models
	@echo "=== 登録済みモデル一覧 ==="
	wsl ollama list

# -------------------------------------------------------------------
# Docker操作（Docker は WSL 内で実行）
# -------------------------------------------------------------------

up:
	wsl bash -c "cd $(PROJ_WSL) && docker compose up --build -d"

down:
	wsl bash -c "cd $(PROJ_WSL) && docker compose down"

logs:
	wsl bash -c "cd $(PROJ_WSL) && docker compose logs -f api"

restart: down up

# -------------------------------------------------------------------
# ローカル開発（Dockerなし）
# -------------------------------------------------------------------

dev-api:
	wsl bash -c "cd $(PROJ_WSL) && uvicorn services.main:app --reload --port 8000"

dev-web:
	cd clients/web && npm run dev
