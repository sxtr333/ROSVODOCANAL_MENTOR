#!/usr/bin/env bash
# Освободить oldssd: удалить тяжёлые модели (~18GB), оставить MENTOR-пилот.
set -euo pipefail
echo "Было:"
ollama list || true
for m in \
  qwen3-coder:30b \
  qwen3-coder-work \
  nemotron-business \
  nemotron-prism-work \
  coder-uncensored \
  "hf.co/Ex0bit/Elbaz-NVIDIA-Nemotron-3-Nano-30B-A3B-PRISM:IQ4_XS" \
  huihui_ai/qwen2.5-coder-abliterate:14b \
  "hf.co/mradermacher/DarkIdol-Llama-3.1-13.3B-Instruct-1.2-Uncensored-i1-GGUF:Q4_K_M" \
  "hf.co/mradermacher/DarkIdol-Llama-3.1-13.3B-Instruct-1.2-Uncensored-i1-GGUF:latest"
do
  ollama rm "$m" 2>/dev/null && echo "удалено: $m" || true
done
echo ""
echo "Стало:"
ollama list || true
echo "Освободи место на oldssd, потом: sudo ./scripts/migrate_ollama_to_main_disk.sh"