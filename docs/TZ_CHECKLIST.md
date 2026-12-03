# Сверка с ТЗ заказчика (кратко)

Полные тексты: `presentator/docs/TZ_PRESENTER.txt`, `mentor/docs/TZ_MENTOR.txt`.

## PRESENTER — обязательные границы

| Требование ТЗ | Как отражено в пилоте |
|---------------|------------------------|
| Сборка полного `.pptx` из шаблона/данных | `deck_builder.py` → `pilot_invest_deck.pptx` |
| Без Web-UI, API/MCP впереди | Пока CLI `run_pilot.py`, FastAPI — P1 |
| Visual Advisor (P2) | Правила + GPU-эмбеддинги (`visual_advisor_gpu.py`) |
| Цифры не от LLM | KPI только из `pilot_manifest.json` |
| Async tasks, MinIO, Postgres | Заглушки в `TASKS.md` P1 |
| Заказчик (19–26.11): свой `python-pptx`, fallback layout | Архитектура DPDC + fallback в ARCHITECTURE.md |

## MENTOR — обязательные границы

| Требование ТЗ | Как отражено в пилоте |
|---------------|------------------------|
| Event → Dedup → дальнейшая обработка | MD5 + semantic GPU dedup (`event_pipeline.py`) |
| Privacy: метаданные вверх, маскирование на клиенте | Синтетические события без ПДн; маскирование — P1 агент |
| Human-in-the-loop L2–L3 | Skill Card + подтверждение наставника в ARCHITECTURE.md |
| Не KPI-контроль сотрудников | Метрики процесса, не рейтинг людей |
| Offline outbox | В плане P1 Python-агента |
| 16 правил Rules Engine | На графе событий — после Skill Compiler MVP |

## Локальный стенд

- GPU: RTX 5070 требует **PyTorch cu128+** (`sm_120`); см. `scripts/setup_venv.sh`.
- CPU: `run_pilot.sh` оборачивает процесс в `cpulimit -l 75`.