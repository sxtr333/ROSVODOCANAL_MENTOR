# Карта компонентов (реализуемая архитектура)

```text
mentor-data/                    # runtime (локально)
├── outbox/pending.jsonl
├── store/events.json
└── skills/*.yaml

src/rosvodo/mentor/
├── agent/tier0.py           # Tier-0 capture
├── outbox.py                # offline-first
├── client.py                # sync → API
├── dedup.py                 # MD5+LRU
├── store.py                 # dev store
├── skill_compiler.py        # YAML Skill Card
├── copilot.py               # контекст → hint
├── prompter_service.py        # L1 session state
├── prompter.py              # TTS
├── server/app.py            # FastAPI
└── cli.py                   # record|sync|compile|guide|serve

docs/
├── MENTOR_DEV.md
└── PROMPTER_COPILOT_SHADOWHINT.md
```

## Поток данных

```mermaid
flowchart LR
  subgraph client [Sensor Layer]
    A[Tier-0 Agent]
    B[Outbox]
  end
  subgraph server [Server Layer]
    I[EventIngester]
    D[Dedup]
    S[Store]
    C[Skill Compiler]
    P[Prompter Copilot]
  end
  A --> B --> I --> D --> S --> C
  S --> P
  P --> H[Hint UI / TTS]
  C --> Y[(Skill Card YAML)]
  Y --> P
```