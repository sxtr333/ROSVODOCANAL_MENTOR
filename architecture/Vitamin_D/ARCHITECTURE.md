# MENTOR: Skill Compiler + Prompter Copilot (вариант Vitamin_D)

**Дедлайн:** презентация 03.12.2026, 5–7 мин.  
**Пилот:** один сквозной процесс ОЦО (1С + браузер + Office).

## 1. Проблема и отличие от коллег

| Подход в группе | Сильные стороны | Риск |
|-----------------|----------------|------|
| Конвейер по ТЗ (Ingest → OCR → Segmentator) | Быстрый MVP | GPU, трафик, шум OCR |
| Центральный AI-оркестратор | Гибкость | Сложность, «чёрный ящик» для ИБ |
| Точечно: 1С-события, Process Mining | Глубина по теме | Нет пути до RPA/телесуфлёра |

**Наш тезис:** Task Mining — это не склад скриншотов, а **компилятор навыков**: из потока действий получаем **версионируемые Skill Cards**, которые питают **Prompter Copilot** (L1 в реальном времени) и RPA (L2–L3).

**Дифференциатор:** корпоративный аналог «копилота в моменте» (идея как у consumer real-time hint apps), но **on-prem**, из **утверждённого YAML**, **без скрытого режима** — см. `docs/PROMPTER_COPILOT_SHADOWHINT.md`.

Созвон 26.11: ставка на UIA + логи 1С + голос эксперта; GPU — в основном **ночью**; пилот — **один процесс**.

## 2. Три слоя

### 2.1. Сенсорный слой (Windows, dual-agent)

```
┌─────────────────────────────────────────────────────────┐
│  Tier-0 (всегда): UIA tree delta + window title + pid   │
│  Tier-1 (по запросу): ROI-скрин + локальное маскирование│
│  Tier-2 (master-class): push-to-talk → якорь шага       │
└─────────────────────────────────────────────────────────┘
         │                    │
   Python Agent          PowerShell Agent (GPO)
   полный сбор           заголовки + toasts
```

**1С / терминал:** два контура — агент в RDP-сессии (1С) + локальный (Excel/Word/PDF), события связываются по `correlation_id` (время + пользователь + сессия).

**Интеграция с работой Павла Степанова:** каноническая **модель события** + сегментация по «контекстным якорям» (документ, договор, заявка) — на сервере, не на клиенте.

### 2.2. Сервер: Evidence Graph (не лента скриншотов)

```
Event → Dedup (hash + semantic sketch) → Evidence Graph (Neo4j или PG + JSONB)
                                              │
                    Night Pipeline ───────────┤
                    (Whisper, точечный OCR)   │
                                              ▼
                              Process Discovery (PM4Py / custom)
                                              │
                                              ▼
                              Skill Compiler → Skill Card (YAML, versioned)
```

- **Днём:** в облако уходит обезличенный **граф метаданных** + редкие ROI после маскирования.
- **Ночью:** тяжёлые модели (Whisper для master-class, PaddleOCR только для узлов с низкой уверенностью UIA).
- **Rules Engine (16 правил):** срабатывает на **рёбрах графа**, не на каждом пикселе.

### 2.3. Prompter Copilot (runtime L1) — отдельный контур

```
┌──────────────────────────────────────────────────────────────────┐
│  ПК сотрудника                                                    │
│  UIA event ──► Outbox ──► EventIngester                         │
│       │                              │                           │
│       └──────────► CopilotEngine ◄───┘ (WS/REST /prompter/hint)│
│                         │                                         │
│              ┌──────────┴──────────┐                               │
│              ▼                     ▼                               │
│     Overlay / Toast (PS)      edge-tts (опц.)                     │
│     Hotkey «что дальше?»      voice_hint из Skill Card            │
└──────────────────────────────────────────────────────────────────┘
```

| Компонент | Код (пилот) | ТЗ |
|-----------|-------------|-----|
| `copilot.py` | match окно ↔ шаг YAML | Prompter |
| `prompter_service.py` | состояние сессии, hotkey | WebSocket `/ws/prompter` |
| `POST /api/v1/prompter/hint` | текст подсказки | Prompter API |
| PowerShell toasts | P1 Windows | §8.2 |

**Задержка:** правила &lt; 50 ms; LLM только перефраз (P2), не новые инструкции.

### 2.4. Исполнение: Autonomy Manager

| Уровень | Поведение | Артефакт |
|---------|-----------|----------|
| L0 | Наблюдение, карты процессов | Process Map |
| L1 | Подсказка следующего шага | Skill Card step N |
| L2 | Полуавтомат (подтверждение) | Playbook |
| L3 | Повторяемый сценарий | RPA script + rollback |

**Эскалация:** новый шаг попадает в Skill Card только после **подтверждения наставником** (1 клик) — снижает риск «автопилота по галлюцинации».

## 3. Skill Card (контракт между mining и RPA)

```yaml
skill_id: oco.invoice.check.v1
version: 3
anchors:
  - app: "1cv8"
    uia_signature: "Документ.СчетФактура"
steps:
  - id: open_list
    ui_target: { role: Table, name: "Список документов" }
    voice_hint: "Открываем реестр за период"
  - id: validate_sum
    rule: amount_matches_contract
    escalate_on_fail: L1
autonomy_max: L2
kpi:
  hint_coverage: 0.82
  median_duration_sec: 240
```

## 4. MCP и связка с PRESENTER

MCP-инструменты (расширение к ТЗ):

- `get_process_map(process_id)` — для аналитика.
- `export_pilot_kpis(process_id)` — JSON для **PRESENTER** (эффекты, было/стало, план-график).
- `propose_skill_card_delta(session_id)` — черновик для наставника.

**На защите:** показать сквозной сценарий «замерили процесс → слайды для инвесткомитета без ручного PowerPoint».

## 5. MVP на 4 недели (после утверждения 10.12)

| Неделя | Результат |
|--------|-----------|
| 1 | Python-агент Tier-0 + outbox + Dedup |
| 2 | Сегментация 1 процесса + черновик Skill Card |
| 3 | **Prompter Copilot** на 5 шагах + overlay/toast + MCP read-only |
| 4 | Night pipeline на тестовом корпусе + метрики KPI |

## 6. Риски и ответы заказчику

| Риск | Митигация |
|------|-----------|
| Нет тестовой 1С | Синтетический UI fixture + запрос Виктору (как у коллег) |
| GPU заняты | Локальная отсечка на ПК; OCR только по ROI |
| ИБ | Маскирование на клиенте; в S3 — только после purge policy |

## 7. Open source стек

FastAPI, Redis, PostgreSQL + pgvector, MinIO, Langfuse, PM4Py, uiautomation, edge-tts, MCP Streamable HTTP — совместимо с ТЗ и Apache 2.0 / MIT.