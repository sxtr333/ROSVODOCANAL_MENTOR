#!/usr/bin/env bash
# Создаёт каталоги моделей на втором SSD и пишет mentor-data/storage.env
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SSD="/media/vitamind/4c7a73b3-6211-4878-98a3-5b4e57620a8d"
ENV_FILE="${ROOT}/mentor-data/storage.env"

pick_base() {
  local try="$SSD/MENTOR_MODELS"
  if [[ -d "$SSD" ]]; then
    if mkdir -p "$try" 2>/dev/null; then
      echo "$try"
      return
    fi
    echo "Диск $SSD смонтирован, но нет прав на запись (корень root)." >&2
    echo "Один раз выполни в терминале:" >&2
    echo "  sudo mkdir -p $try/{ollama,huggingface,torch,artifacts,screenshots}" >&2
    echo "  sudo chown -R \$USER:\$USER $try" >&2
    echo "и снова: ./scripts/setup_storage_offload.sh" >&2
  else
    echo "SSD не смонтирован: $SSD" >&2
  fi
  local fb="${HOME}/MENTOR_MODELS_OFFLOAD"
  mkdir -p "$fb"
  echo "Временно использую $fb (на системном диске /home)." >&2
  echo "$fb"
}

BASE="$(pick_base)"
mkdir -p "$BASE"/{ollama,huggingface,torch,artifacts,screenshots}

cat >"$ENV_FILE" <<EOF
# Сгенерировано setup_storage_offload.sh — source перед pull моделей
export MENTOR_SSD_ROOT="$BASE"
export OLLAMA_MODELS="$BASE/ollama"
export HF_HOME="$BASE/huggingface"
export TRANSFORMERS_CACHE="$BASE/huggingface"
export TORCH_HOME="$BASE/torch"
export MENTOR_ARTIFACTS="$BASE/artifacts"
export MENTOR_SCREENSHOTS="$BASE/screenshots"
# Опционально: свой Ollama на 11435 — см. docs/STORAGE_OFFLOAD.md
# export OLLAMA_HOST=http://127.0.0.1:11435
EOF

if [[ -d "$SSD" ]]; then
  avail="$(df -h "$SSD" | awk 'NR==2 {print $4}')"
  echo "Свободно на $SSD: $avail"
else
  df -h "$BASE" | awk 'NR==2 {print "Свободно на разделе home:", $4}'
fi
echo "OK: $ENV_FILE"
echo "  source $ENV_FILE"