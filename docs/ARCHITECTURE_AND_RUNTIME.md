# MENTOR — архитектура и как это работает (для защиты через GitHub)

**Vitamin_D · пилот ОЦО · фокус 1С + регламент, не слайды.**

**Весь смысл и фрагменты кода в одном месте:** [PROJECT_CODE_LOGIC.md](PROJECT_CODE_LOGIC.md) (без списка всех файлов).

## 1. Зачем проект (одна фраза)

**Skill Compiler** превращает действия оператора в **версионируемые Skill Cards (YAML)**; **Prompter Copilot** в реальном времени подсказывает **следующий шаг регламента** — on-prem, из утверждённой карты, без скрытого «списывания».

## 2. Три слоя (схема)

```text
[ Сотрудник: 1С | браузер | Excel ]
           │
           ▼ Tier-0: окно, заголовок, действие (UIA / RDP-агент)
           ▼ Tier-1: F12 → один кадр → VLM (уточнить форму)
           ▼ Tier-2: master-class эксперта → якоря шагов (ночь)
           │
           ▼ Ingest → Dedup → Evidence Graph → Skill Compiler
           │
           ▼ Skill Card YAML (human-in-the-loop)
           │
           ▼ Prompter L1: «что дальше?» + опц. LLM перефраз
```

| Слой | Сейчас (P0 на dev-ПК) | Цель по ТЗ |
|------|------------------------|------------|
| Сенсоры | `tier0` live/replay, Qt F12 → Ollama VLM | Win agent + GPO PowerShell |
| Сервер | FastAPI `:8010`, ingest, чат, enhance | Postgres, pgvector, night OCR/ASR |
| Copilot | `copilot.py` + `oco.pilot.v1.yaml` | WS `/prompter`, toasts L1 |
| RPA | не в проде | L2–L3 после утверждения карты |

## 3. Взаимодействие с **1С** (главное для заказчика)

**Не патчим конфигурацию и не лезем в СУБД на пилоте.**

1. Оператор работает в **1С:Предприятие 8** (часто через **RDP**): реестры, документы, проверки.
2. Агент фиксирует **контекст**: `app=1cv8`, заголовок окна (`1С — Реестр платежей`), действие (`focus`, `click_filter`, `validate_row`).
3. **Skill Card** сопоставляет контекст со **step N** и текстом подсказки (см. `poc/sample_skill_card.yaml` и логику в приложении к [transcripts/meeting_02_26.11.2026_mentor.txt](../transcripts/meeting_02_26.11.2026_mentor.txt)).
4. Если заголовка мало — **F12**: локальная **qwen2.5vl:7b** читает ROI; регламент всё равно из YAML.
5. **Два агента** (как на созвоне 26.11): в RDP-сессии — 1С; на локальном ПК — Excel/PDF/браузер; склейка по времени и сессии.
6. **Этап 2** (с ИБ): журнал регистрации, OData — для L2–L3, не для первой защиты.

**Тезис для устного ответа:** *«Мы не заменяем 1С — мы читаем контекст рабочего места и выдаём шаг ОЦО из Skill Card.»*

## 4. Программа на машине стажёра (не браузер для демо)

Код в воркспейсе `MENTOR_PRESENTATOR/src/rosvodo/mentor/` (в этот репозиторий **не пушится** — только документация и архитектура).

| Шаг | Команда |
|-----|---------|
| Ollama | `systemctl start ollama` |
| API | `./scripts/restart_copilot_server.sh` → `http://127.0.0.1:8010/health` |
| UI | `./scripts/run_copilot_app.sh` — Qt поверх окон, чат, F12 |

Модели: **qwen2.5:14b-instruct** (чат), **qwen2.5vl:7b** (экран). На 12 GB VRAM — по очереди (`OLLAMA_MAX_LOADED_MODELS=1`).

## 5. Dual-Plane с PRESENTER

- **MENTOR** даёт процесс, подсказки, KPI пилота (hint coverage, время).
- **PRESENTER** кладёт **цифры только из JSON manifest** в pptx — LLM не трогает KPI.
- Связка целевая: MCP `export_pilot_kpis` → репозиторий [ROSVODOCANAL_PRESENTATOR](https://github.com/sxtr333/ROSVODOCANAL_PRESENTATOR).

## 6. Карта файлов в **этом** репозитории (что открывать на защите)

| Файл | Назначение |
|------|------------|
| [architecture/Vitamin_D/ARCHITECTURE.md](../architecture/Vitamin_D/ARCHITECTURE.md) | Полная архитектура, MCP, Skill Card пример |
| [architecture/Vitamin_D/COMPONENTS.md](../architecture/Vitamin_D/COMPONENTS.md) | Модули ↔ ТЗ |
| [docs/ARCHITECTURE_AND_RUNTIME.md](ARCHITECTURE_AND_RUNTIME.md) | Этот документ |
| [docs/REMOTE_HOME.md](REMOTE_HOME.md) | Модели, порты, команды |
| [docs/knowledge/oco_reglament_pilot.md](knowledge/oco_reglament_pilot.md) | Водный/ОЦО контекст |
| [transcripts/meeting_02_26.11.2026_mentor.txt](../transcripts/meeting_02_26.11.2026_mentor.txt) | Созвон + **приложение: 1С по шагам** |
| [poc/sample_skill_card.yaml](../poc/sample_skill_card.yaml) | Контракт YAML |

## 7. Сейчас vs цель (честно)

| | Сейчас | Цель |
|-|--------|------|
| 1С | UI context + YAML | + API/журнал с ИБ |
| Mining | replay / синтетика | Task mining + наставник |
| Prompter | Qt + REST | WS, overlay Windows |
| MCP | в архитектуре | 8 tools в проде |

---

*Обновлено 03.12.2026 — презентация = эти markdown-файлы на GitHub, не .pptx.*