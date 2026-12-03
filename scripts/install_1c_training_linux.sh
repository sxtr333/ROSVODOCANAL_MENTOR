#!/usr/bin/env bash
# Установка учебной платформы 1С из уже скачанного архива (после письма с online.1c.ru).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
[[ -f "$ROOT/mentor-data/storage.env" ]] && source "$ROOT/mentor-data/storage.env"

INPUT="${1:-}"
if [[ -z "$INPUT" || ! -e "$INPUT" ]]; then
  echo "Укажи .run, папку с setup-*.run, .zip или .tar.gz" >&2
  echo "Пример: $0 /home/vitamind/Downloads/training_8_3_27_1508_LinuxRun" >&2
  exit 1
fi

DEST="${MENTOR_ARTIFACTS:-$ROOT/mentor-data/artifacts}/1c/extract"
mkdir -p "$DEST"

if [[ -f "$INPUT" && "$INPUT" == *.run ]]; then
  cp -f "$INPUT" "$DEST/"
  cd "$DEST"
elif [[ -d "$INPUT" ]]; then
  cp -f "$INPUT"/*.run "$DEST/" 2>/dev/null || true
  cd "$DEST"
  [[ -f setup-training-*.run ]] || cp -f "$INPUT"/setup*.run "$DEST/" 2>/dev/null || true
elif [[ -f "$INPUT" && "$INPUT" == *.tar.gz ]]; then
  tar -xzf "$INPUT" -C "$DEST"
  cd "$DEST"
  [[ -d training_*_LinuxRun ]] && cd training_*_LinuxRun || true
else
  cd "$DEST"
  case "$INPUT" in
    *.zip) unzip -o "$INPUT" ;;
    *.rar) unrar x -o+ "$INPUT" ;;
    *) echo "Неизвестный формат: $INPUT" >&2; exit 1 ;;
  esac
fi

found=""
for f in setup-training-*.run setup-thin-*.run setup-full-*.run setup-*.run; do
  [[ -f "$f" ]] && found="$f" && break
done

if [[ -z "$found" ]]; then
  echo "В архиве не найден setup-*.run. Содержимое $DEST:" >&2
  ls -la "$DEST" >&2
  exit 1
fi

chmod +x "$found"
echo "Запуск: sudo ./$found"
echo "После установки клиент обычно: /opt/1cv8/x86_64/*/1cv8"
sudo "./$found"