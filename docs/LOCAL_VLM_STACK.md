# Локальный стек: экран (VLM) + LLM под MENTOR Prompter Copilot

**Короткий ответ:** на RTX 5070 **12 GB** и 61 GB RAM — **да**, нормальный on-prem пилот реален, если не тащить 30B и не «снимать весь экран 30 fps».

## Зачем (по аналогии с copilot для собеседований, но по ТЗ)

| Слой «списывание» | MENTOR (корпоративно) |
|-------------------|------------------------|
| Постоянный захват экрана + облачная VLM | **Только по hotkey** «застрял» / Tier-1 ROI, без фонового стрима |
| LLM придумывает ответ | LLM **только перефразирует** шаг из **Skill Card** |
| Скрытый UI | **Видимый** телесуфлёр + kill switch |

Цепочка для защиты:

```text
UIA / окно (Tier-0) ──► шаг Skill Card (детерминировано)
         │
         ├── optional: screenshot ROI ──► локальная VLM ──► уточнить окно/форма (не ПДн)
         │
         └── optional: локальная LLM ──► короче/понятнее тот же шаг
```

## Бюджет VRAM (один GPU)

| Модель (Ollama) | ~VRAM | Роль |
|-----------------|-------|------|
| `moondream` | ~1.5–2 GB | VLM: «что на экране» по одному кадру |
| `qwen2.5:3b` | ~2–3 GB | Перефраз L1 подсказки |
| `llava:7b` (Q4) | ~5–6 GB | Альтернатива VLM, точнее, медленнее |
| `paraphrase-MiniLM` (CUDA) | ~0.5 GB | Dedup / advisor (уже в проекте) |

**Не одновременно:** `qwen3-coder:30b` / `nemotron-*` (~18 GB) **не влезут** вместе с VLM на 12 GB. Ollama выгружает модель между запросами — для демо: сначала VLM, потом LLM, или только один из слоёв.

## Рекомендация для пилота (03.12)

1. **Ollama** (уже стоит): `ollama pull moondream` + `ollama pull qwen2.5:3b`
2. **Правила остаются главными** (`copilot.py`); VLM/LLM — опции CLI `mentor guide --vision --rephrase`
3. **Linux dev / Windows prod:** захват экрана на Linux — `gnome-screenshot`/`scrot` или путь к PNG; на Windows — ROI + WinRT (отдельный этап)
4. **Шлюз заказчика:** те же вызовы можно проксировать на внутренний OpenAI-compatible endpoint вместо `localhost:11434`

## Хранение (не забивать системный SSD)

См. **`docs/STORAGE_OFFLOAD.md`**: модели на втором диске (~181 GB свободно), файл `mentor-data/storage.env`.

## Установка

```bash
./scripts/setup_storage_offload.sh
source mentor-data/storage.env
./scripts/setup_local_models.sh
source .venv/bin/activate
python -m rosvodo.mentor.cli guide --event-index 5 --vision --rephrase
# или со своим скриншотом:
python -m rosvodo.mentor.cli guide --event-index 5 --screenshot /tmp/screen.png --vision
```

Переменные:

- `OLLAMA_HOST` — по умолчанию `http://127.0.0.1:11434`
- `MENTOR_VLM_MODEL` — по умолчанию `moondream`
- `MENTOR_LLM_MODEL` — по умолчанию `qwen2.5:3b`

## Что сказать на защите

«UX вдохновлён real-time copilot (контекст → подсказка), но у нас **L1 телесуфлёр**: регламент в Skill Card, ИИ не создаёт операции, vision — только по запросу сотрудника, всё on-prem.»