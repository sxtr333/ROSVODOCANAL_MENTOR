"""Простой чат: Enter — текст, Ctrl+Shift+F12 — скрин и ответ (VLM+LLM)."""

from __future__ import annotations

import sys

from PySide6.QtCore import QObject, QThread, Qt, Signal
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from rosvodo.mentor.desktop.hotkeys import hotkey_help, start_global_hotkeys
from rosvodo.mentor.knowledge.chat import chat_reply
from rosvodo.mentor.settings import load_settings
from rosvodo.mentor.vision.assist import capture_and_answer
from rosvodo.mentor.vision.assist import DEFAULT_SCREEN_QUESTION


class Worker(QThread):
    finished_ok = Signal(object)
    finished_err = Signal(str)
    progress = Signal(str, int)

    def __init__(self, fn, *args, **kwargs) -> None:
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self) -> None:
        try:
            self.finished_ok.emit(self._fn(*self._args, **self._kwargs))
        except Exception as exc:
            self.finished_err.emit(str(exc))


class HotkeyBridge(QObject):
    """pynput зовёт из другого потока — только Signal в GUI-поток."""

    screenshot = Signal()


class ProgressWorker(Worker):
    """Worker с callback on_progress → progress signal."""

    def __init__(self, fn, *args, **kwargs) -> None:
        kwargs["on_progress"] = self._emit_progress
        super().__init__(fn, *args, **kwargs)

    def _emit_progress(self, msg: str, pct: int) -> None:
        self.progress.emit(msg, pct)


class SimpleChatWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("MENTOR · скрин + чат")
        self.setMinimumSize(420, 480)
        self.settings = load_settings()
        self._worker: Worker | None = None
        self._pending_question = ""

        w = QWidget()
        self.setCentralWidget(w)
        layout = QVBoxLayout(w)

        self.lbl_status = QLabel("Ollama · готов")
        self.lbl_status.setStyleSheet("color: #8b9bb4; font-size: 11px;")
        layout.addWidget(self.lbl_status)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.hide()
        layout.addWidget(self.progress)

        hint = QLabel(
            "Ctrl+Shift+F12 — весь экран → Qwen-VL (OCR) + LLM (до ~2–3 мин)  ·  Ctrl+Shift+R — текст"
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #6b7a90; font-size: 11px;")
        layout.addWidget(hint)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Sans", 11))
        layout.addWidget(self.log, stretch=1)

        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Вопрос (или пусто + F12 — только по экрану)")
        self.btn_send = QPushButton("Отправить")
        row.addWidget(self.input)
        row.addWidget(self.btn_send)
        layout.addLayout(row)

        self.cb_top = QCheckBox("Поверх окон")
        layout.addWidget(self.cb_top)

        self.btn_send.clicked.connect(self.send_text)
        self.input.returnPressed.connect(self.send_text)
        self.cb_top.toggled.connect(self._always_on_top)

        QShortcut(QKeySequence("Ctrl+Shift+F12"), self, activated=self.send_screen)
        QShortcut(QKeySequence("Ctrl+Shift+R"), self, activated=self.send_text)

        self._hotkey = HotkeyBridge()
        self._hotkey.screenshot.connect(self.send_screen, Qt.ConnectionType.QueuedConnection)
        start_global_hotkeys(lambda: self._hotkey.screenshot.emit())

        self.log.append("MENTOR: локальный VLM + LLM (on-prem).\n")
        self.log.append(hotkey_help())

    def _always_on_top(self, on: bool) -> None:
        flags = self.windowFlags()
        if on:
            self.setWindowFlags(flags | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(flags & ~Qt.WindowType.WindowStaysOnTopHint)
        self.show()

    def _busy(self, msg: str, show_bar: bool = False) -> None:
        self.lbl_status.setText(msg)
        self.btn_send.setEnabled(False)
        if show_bar:
            self.progress.show()
            self.progress.setValue(0)
            self.progress.setFormat("%p% — " + msg)
        else:
            self.progress.setRange(0, 0)
            self.progress.setFormat(msg)
            self.progress.show()

    def _on_progress(self, msg: str, pct: int) -> None:
        self.lbl_status.setText(msg)
        self.progress.setRange(0, 100)
        self.progress.setValue(pct)
        self.progress.setFormat(f"{pct}% — {msg}")

    def _idle(self) -> None:
        self.lbl_status.setText("Ollama · готово")
        self.btn_send.setEnabled(True)
        self.progress.hide()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

    def _run(self, fn, on_ok, on_err=None, *, use_stages: bool = False) -> None:
        if self._worker and self._worker.isRunning():
            self.log.append("\n⏳ Подожди, идёт запрос…")
            return
        self._busy("Старт…", show_bar=use_stages)
        self._worker = ProgressWorker(fn) if use_stages else Worker(fn)
        if use_stages:
            self._worker.progress.connect(self._on_progress, Qt.ConnectionType.QueuedConnection)
        queued = Qt.ConnectionType.QueuedConnection

        def _done_ok(r: object) -> None:
            try:
                on_ok(r)
            except Exception as exc:
                self.log.append(f"\n[ошибка UI] {exc}")
            finally:
                self._idle()

        def _done_err(e: str) -> None:
            try:
                if on_err:
                    on_err(e)
                else:
                    self.log.append(f"\n[ошибка] {e}")
            finally:
                self._idle()

        self._worker.finished_ok.connect(_done_ok, queued)
        self._worker.finished_err.connect(_done_err, queued)
        self._worker.start()

    def send_text(self) -> None:
        text = self.input.text().strip()
        if not text:
            return
        self.input.clear()
        self.log.append(f"\n\n**Ты:** {text}")
        s = load_settings()

        def job(on_progress=None) -> str:
            if on_progress:
                on_progress("LLM… 30–90 с", 40)
            out = chat_reply(s, text)
            if on_progress:
                on_progress("Готово", 100)
            return out

        def ok(reply: str) -> None:
            self.log.append(f"\n**MENTOR:**\n{reply}")

        self._run(job, ok, use_stages=True)

    def send_screen(self) -> None:
        q = self.input.text().strip() or DEFAULT_SCREEN_QUESTION
        if self.input.text().strip():
            self.input.clear()
        self.log.append(f"\n\n**Скрин (F12):** {q[:80]}…")
        s = load_settings()

        def job(on_progress=None) -> dict:
            return capture_and_answer(s, user_text=q, on_progress=on_progress)

        def ok(data: dict) -> None:
            if not data.get("ok"):
                self.log.append(f"\n[скрин] {data.get('error')}")
                return
            vis = data.get("vision") or "—"
            self.log.append(f"\n_Vision:_ {vis[:300]}")
            self.log.append(f"\n**MENTOR:**\n{data.get('answer')}")

        self._run(job, ok, use_stages=True)


def run_simple() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = SimpleChatWindow()
    win.show()
    return app.exec()