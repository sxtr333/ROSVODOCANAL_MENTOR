"""Простой поиск по markdown/txt в mentor-data/knowledge (RAG-light)."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_KB = ROOT / "mentor-data" / "knowledge"

SUPPORTED = {".md", ".txt", ".yaml", ".yml"}


def _iter_files(kb_dir: Path) -> list[Path]:
    if not kb_dir.is_dir():
        return []
    out: list[Path] = []
    for p in sorted(kb_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in SUPPORTED:
            out.append(p)
    return out


def index_stats(kb_dir: Path | None = None) -> dict[str, int | list[str]]:
    base = kb_dir or DEFAULT_KB
    files = _iter_files(base)
    return {
        "files": len(files),
        "paths": [str(f.relative_to(base)) for f in files[:50]],
    }


def _tokenize(q: str) -> list[str]:
    return [w.lower() for w in re.findall(r"\w{3,}", q, re.UNICODE)][:12]


def search_snippets(query: str, kb_dir: Path | None = None, max_chars: int = 6000) -> str:
    base = kb_dir or DEFAULT_KB
    tokens = _tokenize(query)
    if not tokens:
        return load_corpus_snippet(kb_dir=base, max_chars=max_chars)

    scored: list[tuple[int, str, str]] = []
    for path in _iter_files(base):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        for para in paragraphs:
            low = para.lower()
            score = sum(1 for t in tokens if t in low)
            if score:
                scored.append((score, path.name, para))

    scored.sort(key=lambda x: -x[0])
    if not scored:
        return load_corpus_snippet(kb_dir=base, max_chars=max_chars)

    chunks: list[str] = []
    total = 0
    for score, name, para in scored[:20]:
        block = f"### {name} (score={score})\n{para}"
        if total + len(block) > max_chars:
            break
        chunks.append(block)
        total += len(block)
    return "\n\n".join(chunks)


def load_corpus_snippet(kb_dir: Path | None = None, max_chars: int = 4000) -> str:
    base = kb_dir or DEFAULT_KB
    parts: list[str] = []
    total = 0
    for path in _iter_files(base):
        try:
            head = path.read_text(encoding="utf-8", errors="replace")[:2000]
        except OSError:
            continue
        block = f"## {path.name}\n{head}"
        if total + len(block) > max_chars:
            parts.append(block[: max_chars - total])
            break
        parts.append(block)
        total += len(block)
    return "\n\n".join(parts) if parts else "(база знаний пуста — добавь файлы в mentor-data/knowledge/)"