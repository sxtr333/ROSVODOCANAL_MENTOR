# Как я собрал MENTOR (для защиты): архитектура + отрывки **своего** кода

Репозиторий = рабочий проект. Ниже — связный рассказ и **реальные фрагменты** из `src/`, которые можно открыть в VS Code и показать на GitHub.

---

## 1. Что в итоге получилось

**Два контура:**

| Контур | Триггер | Смысл |
|--------|---------|--------|
| **L1 Prompter** | Tier-0 (окно 1С) + Skill Card | Следующий шаг **из YAML**, LLM не придумывает регламент |
| **F12 Copilot** | Скрин + VLM + LLM | «Что на экране» + ответ с **mentor-data/knowledge/** |

Стек: **Python**, **FastAPI :8010**, **Qt (PySide6)**, **Ollama** (`qwen2.5:14b-instruct`, `qwen2.5vl:7b`), **on-prem**.

---

## 2. Skill Card — связь с 1С (я собрал контракт)

Файл `mentor-data/skills/oco.pilot.v1.yaml` — пилот ОЦО: реестр в 1С, браузер, Excel.

```yaml
anchors:
  - app: 1cv8
    title_regex: .*1С — Реестр платежей.*
steps:
  - id: step_2
    ui_target: { name: "1С — Реестр платежей", role: Window }
    action: click_filter
  - id: step_5
    action: validate_row
    voice_hint: Проверяем сумму по договору
```

**Защита:** «Цифры и шаги не из LLM — из утверждённой карты.»

---

## 3. Tier-0: откуда система знает «где я» (1С или нет)

`src/rosvodo/mentor/agent/tier0.py` — на демо Linux **replay** цепочки ОЦО; на Windows — активное окно и `1cv8` по заголовку.

```python
def replay_oco_session(session_id: str | None = None) -> list[EventRecord]:
    script = [
        ("1cv8", "1С — Реестр платежей", "focus", None),
        ("1cv8", "1С — Реестр платежей", "click_filter", None),
        ("browser", "Портал ЛК — договор", "focus", None),
        ("excel", "Сверка.xlsx", "focus", None),
        ("1cv8", "1С — Реестр платежей", "validate_row", "Проверяем сумму по договору"),
    ]
```

---

## 4. Copilot: контекст → шаг (мой детерминированный движок)

`src/rosvodo/mentor/copilot.py` — сопоставление события и якорей YAML.

```python
def _matches_anchor(event: EventRecord, anchor: dict[str, Any]) -> bool:
    app_ok = anchor.get("app", "*") in ("*", event.app) or event.app == anchor.get("app")
    rx = anchor.get("title_regex")
    if rx:
        title_ok = bool(re.search(rx, event.window_title))
    else:
        title_ok = True
    return app_ok and title_ok

def next_hint(event, card, current_step=None) -> CopilotHint:
    idx = locate_step(event, card)
    step = steps[idx]
    text = hint_text(step)
    # текст шага N + «Далее:» шаг N+1
```

Текст шага формирую в `prompter.py`:

```python
def hint_text(step: dict) -> str:
    voice = step.get("voice_hint")
    if voice:
        return voice
    name = step.get("ui_target", {}).get("name", "окно")
    return f"Шаг {step.get('id')}: в «{name}» — {step.get('action', 'действие')}"
```

---

## 5. F12: от нажатия до ответа (главный демо-путь)

### 5.1 Qt: F12 не вешает UI (HotkeyBridge)

`src/rosvodo/mentor/desktop/qt_simple.py` — глобальный hotkey в фоне, обработка в главном потоке Qt.

```python
self._hotkey = HotkeyBridge()
self._hotkey.screenshot.connect(self.send_screen, Qt.ConnectionType.QueuedConnection)
start_global_hotkeys(lambda: self._hotkey.screenshot.emit())

def send_screen(self) -> None:
    q = self.input.text().strip() or DEFAULT_SCREEN_QUESTION
    return capture_and_answer(s, user_text=q, on_progress=on_progress)
```

### 5.2 Скрин одним кадром

`src/rosvodo/mentor/vision/screen.py`:

```python
for cmd in (
    ["gnome-screenshot", "-f", str(out)],
    ["scrot", str(out)],
    ["grim", str(out)],
):
```

### 5.3 Промпт VLM (я его зафиксировал под 1С/ОЦО)

`src/rosvodo/mentor/vision/vlm.py`:

```python
SCREEN_OCR_PROMPT = """Скриншот рабочего стола Linux. Ответ строго на русском, не больше 25 уникальных строк.
1) Перечисли разные видимые надписи: заголовки окон, меню, кнопки, поля, вкладки.
2) Только текст, который реально виден; не выдумывай.
3) ФИО, счета, адреса → [ПДн].
4) Последняя строка: «Главное приложение: …» (1С, MENTOR, браузер и т.д.)."""

VLM_OPTIONS = {"temperature": 0.1, "num_predict": 400, "top_p": 0.85, "repeat_penalty": 1.25}
```

### 5.4 Цепочка VLM → unload → LLM (12 GB VRAM)

`src/rosvodo/mentor/vision/assist.py` — **я добавил** выгрузку VLM перед LLM, иначе Ollama отдаёт 500.

```python
vision_line = compact_vision_text(
    client.generate(
        settings.vlm_model,
        SCREEN_OCR_PROMPT,
        image_path=shot,
        options=VLM_OPTIONS,
        timeout_s=240.0,
        keep_alive=0,
    )
)
client.unload(settings.vlm_model)
time.sleep(1.0)

kb = search_snippets(question, kb_dir=DEFAULT_KB)
merged = f"{question}\n\nКонтекст экрана (VLM): {vision_line}\n\nБаза знаний:\n{kb[:4000]}"
answer = trim_language_bleed(
    client.generate(settings.llm_model, merged, system=CHAT_SYSTEM, options=LLM_OPTIONS)
)
```

### 5.5 Системный промпт LLM (чат и F12)

`src/rosvodo/mentor/knowledge/chat.py`:

```python
CHAT_SYSTEM = """Ты наставник L1 в ОЦО / 1С (Росводоканал). Только русский язык.
Отвечай кратко: пункты, регламент, следующий шаг оператору.
Опирайся на «База знаний». Нет данных — скажи прямо, не выдумывай."""

LLM_OPTIONS = {"temperature": 0.35, "top_p": 0.9, "num_predict": 700, "repeat_penalty": 1.1}
```

### 5.6 RAG-light без векторной БД

`src/rosvodo/mentor/knowledge/store.py` — поиск по словам в `mentor-data/knowledge/*.md`:

```python
def search_snippets(query: str, kb_dir: Path | None = None, max_chars: int = 6000) -> str:
    tokens = _tokenize(query)
    # ранжирование абзацев по совпадению токенов
```

---

## 6. Ollama-клиент (единая точка вызова моделей)

`src/rosvodo/mentor/vision/ollama_client.py`:

```python
body = {"model": model, "prompt": prompt, "stream": False}
if image_path is not None:
    body["images"] = [base64.b64encode(image_path.read_bytes()).decode("ascii")]
r = client.post(f"{self.base_url}/api/generate", json=body)
```

---

## 7. API и запуск (что я поднимаю на защите)

| Компонент | Команда |
|-----------|---------|
| Зависимости | `./scripts/setup_venv.sh` |
| API | `./scripts/restart_copilot_server.sh` → `:8010` |
| Qt UI | `./scripts/run_copilot_app.sh` |

Настройки (пути относительные в репо): `mentor-data/copilot_settings.example.json` → скопировать в `copilot_settings.json` (в git не коммитится).

`OLLAMA_MAX_LOADED_MODELS=1` в скриптах запуска — одна модель в VRAM.

---

## 8. Как объясняю заказчику «сам собрал»

1. **Архитектура Vitamin_D** — Skill Compiler + явный Copilot (см. `architecture/Vitamin_D/ARCHITECTURE.md`).
2. **Свой код пилота** — YAML, `copilot.py`, `tier0.py`, Qt+F12, `assist.py`, промпты в `vlm.py` / `chat.py`.
3. **1С** — не встраивался в платформу; контекст окна + регламент; RDP/два агента — в приложении к транскрипту 26.11.
4. **Честно:** ingest/pgvector/MCP в проде — цель ТЗ; сейчас — **рабочий L1 + F12** на Ollama.

---

## 9. См. также

- [CURRENT_STACK_AND_BUILD.md](CURRENT_STACK_AND_BUILD.md) — железо, venv, таблица библиотек  
- [PROJECT_CODE_LOGIC.md](PROJECT_CODE_LOGIC.md) — краткая схема потоков  
- [ARCHITECTURE_AND_RUNTIME.md](ARCHITECTURE_AND_RUNTIME.md) — порты, модели, таблица файлов  
- [DEMO_ON_SCREEN.md](DEMO_ON_SCREEN.md) — чеклист демо  

*Документ для защиты 03.12.2026 — всё привязано к коду в этом репозитории.*