# Демо на защите: запуск **действующего** MENTOR на этом ПК

Репозиторий теперь содержит **`src/` + `scripts/`** — клон с GitHub = тот же код, что на машине (без `.venv`).

## 1. Подготовка (один раз на ПК)

```bash
git clone git@github.com:sxtr333/ROSVODOCANAL_MENTOR.git
cd ROSVODOCANAL_MENTOR
./scripts/setup_venv.sh          # torch cu128 + зависимости
cp mentor-data/copilot_settings.example.json mentor-data/copilot_settings.json
```

Ollama: модели `qwen2.5:14b-instruct`, `qwen2.5vl:7b` (см. `docs/REMOTE_HOME.md`).

## 2. Запуск за 30 секунд (два терминала)

**Терминал A — API:**

```bash
cd /home/vitamind/my_project/MENTOR_PRESENTATOR   # или каталог clone
./scripts/restart_copilot_server.sh
curl -s http://127.0.0.1:8010/health
```

**Терминал B — Qt Copilot (то, что показываешь на экране):**

```bash
./scripts/run_copilot_app.sh
```

Окно: чат, статус Ollama, **F12** — подсказка по экрану (VLM), skill из YAML.

## 3. Сценарий показа заказчику (1С / ОЦО)

| Шаг | Действие | Что говорить |
|-----|----------|--------------|
| 1 | Открыть GitHub `docs/ARCHITECTURE_AND_RUNTIME.md` | «Архитектура в репо, код рядом в `src/`» |
| 2 | Показать `mentor-data/skills/oco.pilot.v1.yaml` | «Регламент жёстче LLM» |
| 3 | Qt: режим **replay** (если нет Windows/1С) или **live** | «Tier-0: окно 1cv8 → шаг карты» |
| 4 | Нажать F12 (в live — на форме; в replay — синтетика ОЦО) | «VLM уточняет, текст из Skill Card» |
| 5 | Вопрос в чат: «реестр платежей ОЦО» | «RAG из `mentor-data/knowledge/`» |
| 6 | Опционально: `./scripts/run_mentor_demo.sh` | Ingest → dedup → Skill Card |

**Тезис:** не лезем в 1С изнутри — **контекст окна + YAML**; на проде — UIA в RDP-сессии 1С.

## 4. Если нет 1С на Linux

В Qt выставить **tier0_mode: replay** в настройках (или в `copilot_settings.json`).

Синтетика повторяет пилот: реестр 1С → фильтр → браузер → Excel → validate в 1С.

## 5. Чеклист перед Zoom

- [ ] `systemctl is-active ollama` → active  
- [ ] `:8010/health` → ok  
- [ ] Qt открыт, Ollama зелёный в плашке  
- [ ] Закрыть лишние pptx/LibreOffice  
- [ ] `OLLAMA_MAX_LOADED_MODELS=1` если мало VRAM  

## 6. Куда смотреть в коде (1 клик на GitHub)

| Файл | Роль |
|------|------|
| `src/rosvodo/mentor/copilot.py` | Контекст → шаг Skill Card |
| `src/rosvodo/mentor/agent/tier0.py` | 1cv8 / replay |
| `src/rosvodo/mentor/desktop/qt_app.py` | UI, F12, HotkeyBridge |
| `src/rosvodo/mentor/server/app.py` | FastAPI :8010 |
| `mentor-data/skills/oco.pilot.v1.yaml` | Якоря 1С |