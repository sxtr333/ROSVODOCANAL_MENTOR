#!/usr/bin/env bash
# Лёгкие модели под RTX 5070 12GB (Ollama).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -f "$ROOT/mentor-data/storage.env" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/mentor-data/storage.env"
  echo "OLLAMA_MODELS=${OLLAMA_MODELS:-<default>}"
fi
command -v ollama >/dev/null || { echo "Установи Ollama: https://ollama.com"; exit 1; }
echo "Pull VLM (~2GB)..."
ollama pull moondream
echo "Pull LLM rephrase (~2GB)..."
ollama pull qwen2.5:3b
echo "Готово. Проверка:"
ollama list | grep -E 'moondream|qwen2.5' || true