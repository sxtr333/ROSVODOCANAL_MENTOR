"""Локальная база знаний заказчика (файлы on-prem, без облака)."""

from rosvodo.mentor.knowledge.store import index_stats, load_corpus_snippet, search_snippets

__all__ = ["index_stats", "load_corpus_snippet", "search_snippets"]