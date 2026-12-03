# Логика проекта и код (1С → понимание контекста → подсказка)

Один документ для защиты: **что делает программа** и **какой код это реализует**. Полные исходники — в каталоге `src/` этого репозитория.

---

## 1. Поток данных (без OData на пилоте)

```text
Оператор в 1С (окно 1cv8, заголовок формы, действие)
        → Tier-0: EventRecord(app, window_title, action)
        → Skill Card (YAML): anchors + steps
        → copilot.next_hint: текст шага L1
        → (опционально) F12: скрин → VLM → краткий контекст → LLM перефраз + knowledge/
        → (ночь) ingest → dedup → skill_compiler → новая версия YAML
```

**Преобразование** = не выгрузка таблиц 1С, а **события UI + регламент** → понятный следующий шаг и карта процесса.

---

## 2. Skill Card — контракт с 1С (якоря окна)

```yaml
skill_id: oco.pilot.v1
anchors:
  - app: 1cv8
    title_regex: .*1С — Реестр платежей.*
  - app: browser
    title_regex: .*Портал ЛК — договор.*
steps:
  - id: step_1
    ui_target: { name: "1С — Реестр платежей", role: Window }
    action: focus
  - id: step_2
    action: click_filter
  - id: step_5
    action: validate_row
    voice_hint: Проверяем сумму по договору
```

Живой файл: `mentor-data/skills/oco.pilot.v1.yaml`.

---

## 3. Tier-0: «где пользователь» (1С vs Excel vs браузер)

Синтетика пилота ОЦО (Linux demo / replay):

```python
script = [
    ("1cv8", "1С — Реестр платежей", "focus", None),
    ("1cv8", "1С — Реестр платежей", "click_filter", None),
    ("browser", "Портал ЛК — договор", "focus", None),
    ("excel", "Сверка.xlsx", "focus", None),
    ("1cv8", "1С — Реестр платежей", "validate_row", "Проверяем сумму по договору"),
]
```

На Windows: активное окно + при необходимости UIA; заголовок с «1С» → `app = "1cv8"`.

---

## 4. Copilot: контекст → следующий шаг (без галлюцинаций)

```python
def _matches_anchor(event, anchor):
    app_ok = event.app == anchor.get("app") or anchor.get("app") == "*"
    title_ok = re.search(anchor["title_regex"], event.window_title) if anchor.get("title_regex") else True
    return app_ok and title_ok

def next_hint(event, card, current_step=None):
    idx = locate_step(event, card)  # окно + action ↔ step
    step = card["steps"][idx]
    text = hint_text(step)  # voice_hint / ui_target
    # Добавляем «Далее: …» со следующего шага
    return CopilotHint(idx, step["id"], text, confidence=0.92, reason=...)
```

LLM **не выбирает** шаг — только может смягчить формулировку в чате, если включён rephrase.

---

## 5. F12: экран + Ollama (VLM, затем LLM)

```python
# 1) gnome-screenshot / scrot
# 2) VLM: qwen2.5vl:7b, SCREEN_OCR_PROMPT, compact_vision_text (анти-повторы)
# 3) unload VLM (VRAM 12 GB — одна модель за раз)
# 4) LLM: qwen2.5:14b-instruct + фрагменты mentor-data/knowledge/
```

Переменные окружения для стабильности: `OLLAMA_MAX_LOADED_MODELS=1`, после VLM — `ollama stop <vlm>`.

---

## 6. Запуск на ПК

```bash
./scripts/setup_venv.sh
cp mentor-data/copilot_settings.example.json mentor-data/copilot_settings.json
./scripts/restart_copilot_server.sh
./scripts/run_copilot_app.sh
```

Ollama: `qwen2.5:14b-instruct`, `qwen2.5vl:7b`.

---

## 7. Если MENTOR пишет 500 на F12

Частая причина на **RTX 5070 12 GB**: VLM и LLM грузились **одновременно**. Исправление в коде: VLM с `keep_alive: 0`, затем `ollama stop`, пауза, потом LLM. Перезапусти API и Qt после `git pull`.

Чат без F12: работает только LLM — обычно стабильно, если VLM не висит в памяти (`ollama ps`).

---

## 8. Связь с архитектурой Vitamin_D

Сенсоры → Evidence Graph → Skill Compiler → **этот YAML** → Prompter → (MCP) KPI в PRESENTER.  
Текст схемы: `architecture/Vitamin_D/ARCHITECTURE.md`.