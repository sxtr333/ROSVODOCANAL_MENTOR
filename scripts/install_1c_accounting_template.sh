#!/usr/bin/env bash
# Установка шаблона «Бухгалтерия учебная» (Linux setup).
set -euo pipefail
CANDIDATES=(
  "$HOME/Downloads/1C_Buhgalteria_uchebnaya/1С_Бухгалтерия учебная/configs8/AccountingEduc/setup"
  "/mnt/oldssd/models/vitamind_offload/Downloads/1C_Buhgalteria_uchebnaya/1С_Бухгалтерия учебная/configs8/AccountingEduc/setup"
)
for s in "${CANDIDATES[@]}"; do
  if [[ -f "$s" ]]; then
    echo "Найден: $s"
    cd "$(dirname "$s")"
    chmod +x setup
    exec ./setup
  fi
done
echo "Не нашёл setup. Ищи: find \$HOME /mnt -name setup -path '*/AccountingEduc/*' 2>/dev/null"
exit 1