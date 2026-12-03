# Шпаргалка с любого ПК (GitHub → Росводоканал УИИ)

Обновлено для защиты **03.12.2026**. Полный код и `src/` — только на домашней машине  
`vitamind@…:/home/vitamind/my_project/MENTOR_PRESENTATOR`. В GitHub — архитектура, пилотные данные и водный контекст.

## Репозитории (sxtr333)

| Продукт | URL |
|---------|-----|
| MENTOR | https://github.com/sxtr333/ROSVODOCANAL_MENTOR |
| PRESENTER | https://github.com/sxtr333/ROSVODOCANAL_PRESENTATOR |

Push с домашнего ПК: [SSH_AND_DEPLOY.md](SSH_AND_DEPLOY.md)

## Железо и модели (домашний ПК)

| Параметр | Значение |
|----------|----------|
| GPU | NVIDIA GeForce **RTX 5070**, 12 GB VRAM |
| RAM | ~61 GB |
| Ollama models dir | `/mnt/oldssd/ai/ollama/models` (`mentor-data/storage.env`) |
| LLM чат | `qwen2.5:14b-instruct` (~9 GB) |
| VLM экран (F12) | `qwen2.5vl:7b` (~6 GB) |
| Embeddings / advisor | `sentence-transformers/paraphrase-MiniLM-L3-v2` on **CUDA** |

Рекомендация при лимите VRAM: `OLLAMA_MAX_LOADED_MODELS=1` — LLM и VLM по очереди, не одновременно.

## Сервисы на домашней машине

| Сервис | Порт / команда | Назначение |
|--------|----------------|------------|
| Ollama | `11434` | LLM + VLM |
| MENTOR Copilot API | `8010` | `./scripts/restart_copilot_server.sh` |
| Qt Copilot (F12) | — | `./scripts/run_copilot_app.sh` |
| Веб-заглушка | `http://127.0.0.1:8010/desktop` | чат без Qt |

Health: `curl -s http://127.0.0.1:8010/health`

## Быстрый прогон (GPU)

```bash
cd /home/vitamind/my_project/MENTOR_PRESENTATOR
./scripts/run_pilot.sh          # Visual Advisor CUDA + pilot_invest_deck.pptx
./scripts/restart_copilot_server.sh
./scripts/run_copilot_app.sh    # F12 → VLM, чат → LLM
```

Артефакты: `output/generated/pilot_invest_deck.pptx`, `pilot_run_summary.json`.

## Пилот: вода / ОЦО (смысл для заказчика)

**Процесс:** ОЦО в связке **1С + браузер + Excel**.  
**MENTOR:** сенсоры → Evidence → **Skill Card (YAML)** → явный Prompter Copilot (on-prem, не «теневой» copilot).  
**PRESENTER:** **Dual-Plane** — нарратив (LLM позже, P1) vs **цифры только из manifest/Excel** (python-pptx, без галлюцинаций KPI).

KPI и датасеты для слайдов (синтетика пилота):

- `data/pilot_manifest.json` — заголовок, KPI-таблица, `datasets_for_advisor`
- `data/presenter_water_pilot.json` — расширенный сценарий «вода / инвесткомитет»

В репозитории PRESENTER лежит копия manifest в `data/`.

## База знаний (водный / ОЦО контекст)

| Файл | Содержание |
|------|------------|
| `docs/CUSTOMER_KNOWLEDGE.md` | откуда брать регламенты, ИБ |
| `mentor-data/knowledge/oco_reglament_pilot.md` | черновик регламента ОЦО |
| `mentor-data/knowledge/buhgalteria_uchebnaya_start.md` | учебный контур 1С |
| `mentor-data/skills/*.yaml` | жёсткие Skill Cards |

Копии для GitHub: `docs/knowledge/` в репозитории MENTOR (без ПДн).

## Сейчас vs цель (честно для защиты)

| Компонент | Сейчас (P0) | Цель (ТЗ) |
|-----------|-------------|-----------|
| Presenter API `POST /v1/decks` | скрипты `deck_builder`, `run_pilot` | FastAPI + MCP + MinIO |
| MENTOR API | частично `:8010`, Qt + Ollama | полный pipeline + pgvector |
| KPI на слайдах | JSON manifest | MCP `export_pilot_kpis` |
| LLM в Presenter | нет в data-plane | только outline P1 |

## Презентации (локально, не в git)

`presentator/architecture/Vitamin_D/*.pptx`, `mentor/.../MENTOR_vision_deck.pptx` — открывать через  
`libreoffice --impress путь/к/файлу.pptx`.

## Другая документация в `docs/`

- [MENTOR_DEV.md](MENTOR_DEV.md) — Skill Compiler demo  
- [LOCAL_VLM_STACK.md](LOCAL_VLM_STACK.md) — VLM/LLM бюджет  
- [STORAGE_OFFLOAD.md](STORAGE_OFFLOAD.md) — второй диск под модели  
- [TZ_CHECKLIST.md](TZ_CHECKLIST.md) — якоря ТЗ  