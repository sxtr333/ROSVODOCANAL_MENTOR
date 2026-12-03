#!/usr/bin/env bash
# Перенос Ollama с /mnt/oldssd (забит) на основной диск.
# Запуск: сначала освободи место (шаг 1), потом: sudo ./scripts/migrate_ollama_to_main_disk.sh
set -euo pipefail

OLD="/mnt/oldssd/ai/ollama/models"
NEW="/home/vitamind/ollama-models"
CONF="/etc/systemd/system/ollama.service.d/mount.conf"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [[ "${EUID:-0}" -ne 0 ]]; then
  echo "=== Шаг 0: без sudo (ручной) ==="
  echo "На oldssd занято ~54 GB моделей. На / свободно ~$(df -h / | awk 'NR==2{print $4}')."
  echo ""
  echo "1) Удали тяжёлые модели, оставь только для MENTOR:"
  echo "   ollama rm qwen3-coder:30b"
  echo "   ollama rm nemotron-business nemotron-prism-work qwen3-coder-work"
  echo "   ollama rm hf.co/Ex0bit/...  # по желанию"
  echo "   ollama list"
  echo ""
  echo "2) Минимум для демо: moondream + darkidol-russian ИЛИ qwen2.5:3b"
  echo ""
  echo "3) Затем:"
  echo "   sudo $0"
  exit 1
fi

systemctl stop ollama
mkdir -p "$NEW"
chown ollama:ollama "$NEW"

if [[ -d "$OLD" ]]; then
  echo "Копирую $OLD -> $NEW (может занять время)..."
  rsync -a "$OLD/" "$NEW/"
  chown -R ollama:ollama "$NEW"
fi

mkdir -p /etc/systemd/system/ollama.service.d
cat >"$CONF" <<EOF
[Service]
Environment="OLLAMA_MODELS=$NEW"
Environment="OLLAMA_KEEP_ALIVE=5m"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
EOF

# убрать жёсткую привязку к oldssd если была
sed -i '/RequiresMountsFor=\\/mnt\\/oldssd/d' "$CONF" 2>/dev/null || true

systemctl daemon-reload
systemctl start ollama

cat >"$ROOT/mentor-data/storage.env" <<ENVEOF
# Ollama на основном диске (после migrate_ollama_to_main_disk.sh)
export MENTOR_SSD_ROOT="/home/vitamind/ollama-models"
export OLLAMA_MODELS="/home/vitamind/ollama-models"
export HF_HOME="$HOME/MENTOR_MODELS_OFFLOAD/huggingface"
export TRANSFORMERS_CACHE="$HOME/MENTOR_MODELS_OFFLOAD/huggingface"
export TORCH_HOME="$HOME/MENTOR_MODELS_OFFLOAD/torch"
export MENTOR_ARTIFACTS="$HOME/MENTOR_MODELS_OFFLOAD/artifacts"
export MENTOR_SCREENSHOTS="$HOME/MENTOR_MODELS_OFFLOAD/screenshots"
ENVEOF
chown vitamind:vitamind "$ROOT/mentor-data/storage.env" 2>/dev/null || true

echo "OK: OLLAMA_MODELS=$NEW"
ollama list || true
df -h / /mnt/oldssd