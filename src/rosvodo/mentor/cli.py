"""CLI: mentor record | sync | compile | serve | prompt."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "mentor-data"
OUTBOX = DATA / "outbox"
DEFAULT_URL = "http://127.0.0.1:8010"


def cmd_record(args: argparse.Namespace) -> int:
    from rosvodo.mentor.agent.tier0 import collect
    from rosvodo.mentor.outbox import Outbox

    sid = args.session or str(uuid.uuid4())
    events = collect(args.mode, session_id=sid)
    ob = Outbox(OUTBOX)
    ob.append_many(events)
    meta = DATA / "last_session.json"
    meta.write_text(json.dumps({"session_id": sid, "events": len(events)}, indent=2), encoding="utf-8")
    print(f"session_id={sid} events={len(events)} outbox_pending={ob.pending_count()}")
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    from rosvodo.mentor.client import push_events
    from rosvodo.mentor.outbox import Outbox

    ob = Outbox(OUTBOX)
    pending = list(ob.iter_pending())
    if not pending:
        print("outbox пуст")
        return 0
    resp = push_events(args.url, pending)
    ob.clear_pending(pending)
    print(json.dumps(resp, ensure_ascii=False, indent=2))
    return 0


def cmd_compile(args: argparse.Namespace) -> int:
    from rosvodo.mentor.client import compile_skill

    sid = args.session
    if not sid:
        meta = DATA / "last_session.json"
        if meta.exists():
            sid = json.loads(meta.read_text(encoding="utf-8"))["session_id"]
    if not sid:
        print("укажи --session или сначала record", file=sys.stderr)
        return 1
    resp = compile_skill(args.url, sid, skill_id=args.skill_id)
    print(json.dumps(resp, ensure_ascii=False, indent=2))
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    import yaml

    from rosvodo.mentor.prompter import hint_text, speak

    path = Path(args.skill_yaml)
    if not path.exists():
        print(f"нет файла {path}", file=sys.stderr)
        return 1
    card = yaml.safe_load(path.read_text(encoding="utf-8"))
    step = card["steps"][args.step]
    text = hint_text(step)
    print(text)
    out = DATA / "prompter" / f"step_{args.step}.mp3"
    speak(text, out)
    if out.exists():
        print(f"audio: {out}")
    return 0


def cmd_guide(args: argparse.Namespace) -> int:
    from rosvodo.mentor.agent.tier0 import collect
    from rosvodo.mentor.copilot import guide_for_event

    skill = Path(args.skill_yaml)
    if not skill.exists():
        print(f"нет {skill}", file=sys.stderr)
        return 1
    events = collect("replay", session_id="guide-demo") if args.replay else collect("live", session_id="guide-demo")
    ev = events[args.event_index]
    hint = guide_for_event(ev, skill)
    text = hint.text
    reason = hint.reason

    if args.vision or args.screenshot:
        from rosvodo.mentor.vision import capture_screenshot, vision_context_line

        shot = Path(args.screenshot) if args.screenshot else capture_screenshot()
        if shot and shot.exists():
            line = vision_context_line(shot)
            print(f"[vision] {shot.name}: {line}")
            reason = f"{reason}; vision={line[:120]}"
        elif args.vision:
            print("[vision] скриншот недоступен (нет DISPLAY или утилиты)", file=sys.stderr)

    if args.rephrase:
        from rosvodo.mentor.vision import rephrase_hint

        text = rephrase_hint(text)

    print(f"[{hint.step_id} conf={hint.confidence}] {text}")
    print(f"({reason})")
    return 0


def cmd_app(args: argparse.Namespace) -> int:
    if getattr(args, "simple", False) or not getattr(args, "full", False):
        from rosvodo.mentor.desktop.qt_simple import run_simple

        return run_simple()
    from rosvodo.mentor.desktop.qt_app import run_desktop

    return run_desktop()


def cmd_copilot(_: argparse.Namespace) -> int:
    import webbrowser

    import uvicorn

    url = "http://127.0.0.1:8010/desktop"
    print(f"Copilot Shell → {url}")
    webbrowser.open(url)
    uvicorn.run(
        "rosvodo.mentor.server.app:app",
        host="127.0.0.1",
        port=8010,
        reload=False,
    )
    return 0


def cmd_serve(_: argparse.Namespace) -> int:
    import uvicorn

    uvicorn.run(
        "rosvodo.mentor.server.app:app",
        host="127.0.0.1",
        port=8010,
        reload=False,
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="mentor", description="MENTOR Skill Compiler dev CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser("record", help="Tier-0 → outbox")
    p_rec.add_argument("--mode", choices=["replay", "live"], default="replay")
    p_rec.add_argument("--session", default=None)
    p_rec.set_defaults(func=cmd_record)

    p_syn = sub.add_parser("sync", help="outbox → API")
    p_syn.add_argument("--url", default=DEFAULT_URL)
    p_syn.set_defaults(func=cmd_sync)

    p_cmp = sub.add_parser("compile", help="session → Skill Card YAML")
    p_cmp.add_argument("--url", default=DEFAULT_URL)
    p_cmp.add_argument("--session", default=None)
    p_cmp.add_argument("--skill-id", default="oco.pilot.v1")
    p_cmp.set_defaults(func=cmd_compile)

    p_pr = sub.add_parser("prompt", help="озвучка шага Skill Card (edge-tts)")
    p_pr.add_argument("--skill-yaml", default=str(DATA / "skills" / "oco.pilot.v1.yaml"))
    p_pr.add_argument("--step", type=int, default=0)
    p_pr.set_defaults(func=cmd_prompt)

    p_srv = sub.add_parser("serve", help="FastAPI EventIngester :8010")
    p_srv.set_defaults(func=cmd_serve)

    p_cop = sub.add_parser("copilot", help="Copilot Shell (браузер + API :8010)")
    p_cop.set_defaults(func=cmd_copilot)

    p_app = sub.add_parser("app", help="Нативное окно (по умолчанию: простой чат+скрин)")
    p_app.add_argument("--full", action="store_true", help="Полная панель L1 + настройки")
    p_app.set_defaults(func=cmd_app)

    p_guide = sub.add_parser("guide", help="Prompter Copilot — подсказка по контексту (ShadowHint-like)")
    p_guide.add_argument("--skill-yaml", default=str(DATA / "skills" / "oco.pilot.v1.yaml"))
    p_guide.add_argument("--replay", action="store_true", default=True)
    p_guide.add_argument("--live", dest="replay", action="store_false")
    p_guide.add_argument("--event-index", type=int, default=5)
    p_guide.add_argument("--vision", action="store_true", help="Tier-1: локальная VLM по скриншоту")
    p_guide.add_argument("--screenshot", default=None, help="PNG вместо автозахвата")
    p_guide.add_argument("--rephrase", action="store_true", help="Tier-1: локальная LLM перефразирует подсказку")
    p_guide.set_defaults(func=cmd_guide)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())