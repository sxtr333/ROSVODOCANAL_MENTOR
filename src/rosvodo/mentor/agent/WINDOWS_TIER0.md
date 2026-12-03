# Tier-0 на Windows (план P1)

```text
[UIAutomation WindowSensor] → EventRecord → Outbox (pending.jsonl)
         │ offline OK
         ▼
    POST /api/v1/events  (тот же контракт, что в cli sync)
```

- Период опроса: 5–10 с (ТЗ §8.1).
- Маскирование паролей — OpenCV до Tier-1 ROI (отдельная задача).
- 1С + RDP: `correlation_id` = session + `terminal_session_id`.

Минимальный прототип агента — копия `tier0.replay_oco_session` с записью в `%LOCALAPPDATA%\mentor\outbox`.