# Текущая архитектура и сборка на dev-ПК (Vitamin_D)

Как **на этом компьютере** собран рабочий MENTOR + связка с PRESENTER-пилотом: железо, каталоги, библиотеки, внешние сервисы.

---

## 1. Железо и софт хоста (факт)

| Ресурс | Значение |
|--------|----------|
| GPU | NVIDIA GeForce **RTX 5070**, 12 GB VRAM (CUDA sm_120, wheel **cu128**) |
| RAM | ~61 GB |
| ОС | Linux (демо Qt + replay Tier-0); целевой прод — **Windows + RDP** для 1С |
| LLM/VLM | **Ollama** (systemd), модели вынесены на второй диск (`mentor-data/storage.env`) |
| Модели Ollama | `qwen2.5:14b-instruct` (чат), `qwen2.5vl:7b` (скрин F12) |

Embeddings пилота PRESENTER: `sentence-transformers/paraphrase-MiniLM-L3-v2` на CUDA (отдельно от Qt).

---

## 2. Архитектура **текущего** кода (как на машине)

```text
┌─────────────────────────────────────────────────────────────┐
│  Qt Copilot (PySide6)          run_copilot_app.sh            │
│  · чат Enter → chat.py                                        │
│  · F12 / Ctrl+Shift+F12 → vision/assist.py                   │
│  · HotkeyBridge (pynput) → главный поток Qt                  │
└──────────────────────────┬──────────────────────────────────┘
                           │ httpx (опц.) / load_settings
┌──────────────────────────▼──────────────────────────────────┐
│  FastAPI  :8010              restart_copilot_server.sh       │
│  · /health, /api/v1/copilot/*, /desktop (static)           │
│  · uvicorn                                                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
  copilot.py         knowledge/          vision/
  prompter.py        store.py (md)       screen.py → PNG
  tier0.py           chat.py             ollama_client.py
  skill YAML         CHAT_SYSTEM         → Ollama :11434

┌─────────────────────────────────────────────────────────────┐
│  rosvodo.presenter (тот же venv) — run_pilot.sh              │
│  deck_builder + visual_advisor_gpu (torch + MiniLM)          │
└─────────────────────────────────────────────────────────────┘
```

**Идея:** правило и YAML **раньше** LLM; LLM только чат/F12 и опциональный rephrase.

---

## 3. Как устроен репозиторий на диске

На ПК стажёра:

```text
MENTOR_PRESENTATOR/          ← рабочая папка (VS Code)
├── .venv/                   ← python3 -m venv (не в git)
├── src/rosvodo/             ← весь код (в git: mentor/src/)
├── scripts/                 ← запуск
├── mentor-data/
│   ├── skills/*.yaml
│   ├── knowledge/*.md
│   ├── copilot_settings.json   (локально, не в git)
│   └── storage.env             (пути Ollama/HF, не в git)
├── data/                    ← pilot manifest JSON
└── mentor/                  ← клон GitHub ROSVODOCANAL_MENTOR (push сюда)
```

После `git clone` GitHub можно работать **из корня клона** — там уже `src/`, `scripts/`, `requirements-pilot.txt`.

---

## 4. Сборка окружения на этом ПК (что делали мы)

```bash
cd /home/vitamind/my_project/MENTOR_PRESENTATOR   # или каталог clone
./scripts/setup_venv.sh
# PyTorch 2.x + cu128 для RTX 5070, затем requirements-pilot.txt

./scripts/setup_desktop_app.sh   # при необходимости догнать PySide6 + pynput

cp mentor-data/copilot_settings.example.json mentor-data/copilot_settings.json

# опционально: модели Ollama на SSD
source mentor-data/storage.env   # после setup_storage_offload.sh

systemctl start ollama
ollama pull qwen2.5:14b-instruct
ollama pull qwen2.5vl:7b
```

Запуск:

```bash
./scripts/restart_copilot_server.sh
./scripts/run_copilot_app.sh
./scripts/run_pilot.sh          # PRESENTER: GPU embeddings + .pptx
```

Переменные для стабильности VRAM:

```bash
export OLLAMA_MAX_LOADED_MODELS=1
```

(прописано в `restart_copilot_server.sh` и `run_copilot_app.sh`.)

---

## 5. Python-библиотеки (`requirements-pilot.txt` + torch)

| Пакет | Версия (мин.) | Где используем |
|-------|----------------|----------------|
| **torch**, torchvision | cu128 wheel | `visual_advisor_gpu`, CUDA для sentence-transformers |
| **sentence-transformers** | ≥3.0 | Dedup / Visual Advisor в пилоте PRESENTER |
| **numpy** | ≥1.26 | advisor, эмбеддинги |
| **fastapi** | ≥0.115 | HTTP API MENTOR |
| **uvicorn[standard]** | ≥0.32 | сервер `:8010` |
| **httpx** | ≥0.27 | клиент Ollama, health-check |
| **PyYAML** | ≥6.0 | Skill Cards |
| **PySide6** | ≥6.6 | Qt Copilot UI |
| **pynput** | ≥1.7.6 | глобальный F12 (Linux) |
| **edge-tts** | ≥6.1 | опционально озвучка подсказки L1 |
| **python-pptx** | ≥1.0.2 | сборка deck (presenter) |
| **psutil** | win only | Tier-0 Windows: имя процесса 1cv8 |

**Не в pip:** Ollama (бинарник), **gnome-screenshot** / **scrot** / **grim** (скрин Linux), **cpulimit** (ограничение CPU в `run_pilot.sh`).

---

## 6. Внешние сервисы (локально)

| Сервис | Порт | Роль |
|--------|------|------|
| Ollama | 11434 | LLM + VLM |
| EventIngester API | 8010 | copilot settings, enhance, статика `/desktop` |

Модели **не** в Docker на пилоте — прямой `localhost`.

---

## 7. Соответствие ТЗ (честно)

| Блок ТЗ | На этом ПК |
|---------|------------|
| Prompter L1 | ✅ Qt + YAML + tier0 |
| Ingest / pgvector | 🔶 demo pipeline, без прод-БД |
| Night OCR/ASR | 🔶 задумано в ARCHITECTURE.md |
| MCP 8 tools | 🔶 описано, KPI → Presenter через JSON manifest |
| 1С API | ❌ пилот: UI context + Skill Card |

---

## 8. Связанные документы

- [HOW_I_BUILT_IT.md](HOW_I_BUILT_IT.md) — отрывки кода и F12  
- [PROJECT_CODE_LOGIC.md](PROJECT_CODE_LOGIC.md) — поток 1С → подсказка  
- [ARCHITECTURE_AND_RUNTIME.md](ARCHITECTURE_AND_RUNTIME.md) — порты, демо  
- [REMOTE_HOME.md](REMOTE_HOME.md) — шпаргалка с любого ПК  
- `architecture/Vitamin_D/ARCHITECTURE.md` — целевая Vitamin_D  
- `requirements-pilot.txt` — список зависимостей в корне репо  

*Обновлено 03.12.2026.*