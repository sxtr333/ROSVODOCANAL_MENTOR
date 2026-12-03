"""Нативное окно MENTOR Copilot (Qt6) — Ubuntu / Windows, без браузера."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, QThread, QTimer, Qt, Signal
from PySide6.QtGui import QAction, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from rosvodo.mentor.copilot_facade import build_hint, hotkey_next, ollama_health
from rosvodo.mentor.desktop.hotkeys import hotkey_help, start_global_hotkeys
from rosvodo.mentor.knowledge.chat import chat_reply
from rosvodo.mentor.knowledge.store import DEFAULT_KB, index_stats
from rosvodo.mentor.settings import CopilotSettings, load_settings, save_settings
from rosvodo.mentor.vision.screen import capture_screenshot


class HotkeyBridge(QObject):
    screenshot = Signal()


class Worker(QThread):
    finished_ok = Signal(object)
    finished_err = Signal(str)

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


class CopilotWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("MENTOR Copilot Shell")
        self.setMinimumSize(480, 620)
        self.settings = load_settings()
        self._worker: Worker | None = None
        self._last_shot: Path | None = None

        tabs = QTabWidget()
        self.setCentralWidget(tabs)
        tabs.addTab(self._build_copilot_tab(), "Подсказка L1")
        tabs.addTab(self._build_chat_tab(), "Чат + база знаний")

        quit_act = QAction("Выход", self)
        quit_act.triggered.connect(QApplication.quit)
        self.menuBar().addMenu("Файл").addAction(quit_act)
        help_act = QAction("Горячие клавиши", self)
        help_act.triggered.connect(
            lambda: self.lbl_meta.setText(hotkey_help()) if hasattr(self, "lbl_meta") else None
        )
        self.menuBar().addMenu("Справка").addAction(help_act)

        self._poll = QTimer(self)
        self._poll.timeout.connect(lambda: self.refresh_hint(False))

        QShortcut(QKeySequence("Ctrl+Shift+F12"), self, activated=self.grab_screen)
        QShortcut(QKeySequence("Ctrl+Shift+R"), self, activated=self.send_chat)

        self._hotkey = HotkeyBridge()
        self._hotkey.screenshot.connect(self.grab_screen, Qt.ConnectionType.QueuedConnection)
        start_global_hotkeys(lambda: self._hotkey.screenshot.emit())

        self.apply_settings_to_ui()
        self.setup_poll()
        self.on_ping()
        self.refresh_hint(False)

    def _build_copilot_tab(self) -> QWidget:
        w = QWidget()
        root = QVBoxLayout(w)

        status_row = QHBoxLayout()
        self.lbl_ollama = QLabel("Ollama …")
        root.addLayout(status_row)
        status_row.addWidget(self.lbl_ollama)
        status_row.addStretch()

        grp_conn = QGroupBox("Модель и API")
        form = QFormLayout(grp_conn)
        self.ed_ollama = QLineEdit()
        self.ed_llm = QLineEdit()
        self.ed_vlm = QLineEdit()
        self.cb_rephrase = QCheckBox("Перефраз (Tier-1)")
        self.cb_vision = QCheckBox("Vision при обновлении")
        self.cb_top = QCheckBox("Поверх окон")
        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(["live", "replay"])
        form.addRow("Ollama host", self.ed_ollama)
        form.addRow("LLM", self.ed_llm)
        form.addRow("VLM", self.ed_vlm)
        form.addRow(self.cb_rephrase)
        form.addRow(self.cb_vision)
        form.addRow("Контекст", self.cmb_mode)
        form.addRow(self.cb_top)
        root.addWidget(grp_conn)

        btn_row = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_ping = QPushButton("Проверить Ollama")
        self.btn_shot = QPushButton("Скрин (Ctrl+Shift+F12)")
        btn_row.addWidget(self.btn_save)
        btn_row.addWidget(self.btn_ping)
        btn_row.addWidget(self.btn_shot)
        root.addLayout(btn_row)

        grp_hint = QGroupBox("Подсказка L1")
        hint_l = QVBoxLayout(grp_hint)
        self.lbl_context = QLabel("—")
        self.lbl_context.setWordWrap(True)
        self.txt_hint = QTextEdit()
        self.txt_hint.setReadOnly(True)
        hint_font = QFont()
        hint_font.setPointSize(11)
        self.txt_hint.setFont(hint_font)
        self.lbl_meta = QLabel()
        self.lbl_meta.setWordWrap(True)
        self.cb_poll = QCheckBox("Авто-опрос (4 с)")
        self.cb_poll.setChecked(True)
        hint_l.addWidget(self.lbl_context)
        hint_l.addWidget(self.txt_hint)
        hint_l.addWidget(self.lbl_meta)
        hint_l.addWidget(self.cb_poll)
        root.addWidget(grp_hint)

        act_row = QHBoxLayout()
        self.btn_refresh = QPushButton("Обновить")
        self.btn_next = QPushButton("Дальше")
        act_row.addWidget(self.btn_refresh)
        act_row.addWidget(self.btn_next)
        root.addLayout(act_row)

        self.btn_save.clicked.connect(self.on_save)
        self.btn_ping.clicked.connect(self.on_ping)
        self.btn_refresh.clicked.connect(lambda: self.refresh_hint(True))
        self.btn_next.clicked.connect(self.on_next)
        self.btn_shot.clicked.connect(self.grab_screen)
        self.cb_top.toggled.connect(self.on_always_on_top)
        self.cb_poll.toggled.connect(self.setup_poll)
        return w

    def _build_chat_tab(self) -> QWidget:
        w = QWidget()
        root = QVBoxLayout(w)
        stats = index_stats(DEFAULT_KB)
        self.lbl_kb = QLabel(
            f"База знаний: {stats['files']} файлов в {DEFAULT_KB.name}/"
        )
        self.lbl_kb.setWordWrap(True)
        root.addWidget(self.lbl_kb)

        self.lbl_shot = QLabel("Скриншот: нет")
        root.addWidget(self.lbl_shot)

        self.txt_chat_log = QTextEdit()
        self.txt_chat_log.setReadOnly(True)
        self.txt_chat_log.setPlaceholderText("Диалог с локальной моделью…")
        root.addWidget(self.txt_chat_log)

        row = QHBoxLayout()
        self.ed_chat = QLineEdit()
        self.ed_chat.setPlaceholderText("Спроси: что сделать в 1С на этом шаге?")
        self.btn_send = QPushButton("Отправить (Ctrl+Shift+R)")
        row.addWidget(self.ed_chat)
        row.addWidget(self.btn_send)
        root.addLayout(row)

        self.btn_send.clicked.connect(self.send_chat)
        self.ed_chat.returnPressed.connect(self.send_chat)
        return w

    def apply_settings_to_ui(self) -> None:
        s = self.settings
        self.ed_ollama.setText(s.ollama_host)
        self.ed_llm.setText(s.llm_model)
        self.ed_vlm.setText(s.vlm_model)
        self.cb_rephrase.setChecked(s.enable_rephrase)
        self.cb_vision.setChecked(s.enable_vision)
        idx = self.cmb_mode.findText(s.tier0_mode)
        if idx >= 0:
            self.cmb_mode.setCurrentIndex(idx)

    def ui_to_settings(self) -> CopilotSettings:
        data = self.settings.model_dump()
        data.update(
            {
                "ollama_host": self.ed_ollama.text().strip(),
                "llm_model": self.ed_llm.text().strip(),
                "vlm_model": self.ed_vlm.text().strip(),
                "enable_rephrase": self.cb_rephrase.isChecked(),
                "enable_vision": self.cb_vision.isChecked(),
                "tier0_mode": self.cmb_mode.currentText(),
            }
        )
        return CopilotSettings.model_validate(data)

    def grab_screen(self) -> None:
        shot = capture_screenshot()
        if shot and shot.exists():
            self._last_shot = shot
            self.lbl_shot.setText(f"Скриншот: {shot.name}")
            if hasattr(self, "lbl_meta"):
                self.lbl_meta.setText(f"Захват экрана: {shot}")
        else:
            self.lbl_shot.setText("Скриншот: не удалось (DISPLAY / утилита)")
            if hasattr(self, "lbl_meta"):
                self.lbl_meta.setText("Установи gnome-screenshot, scrot или grim")

    def on_always_on_top(self, on: bool) -> None:
        flags = self.windowFlags()
        if on:
            self.setWindowFlags(flags | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(flags & ~Qt.WindowType.WindowStaysOnTopHint)
        self.show()

    def on_save(self) -> None:
        self.settings = self.ui_to_settings()
        save_settings(self.settings)
        self.on_ping()
        self.refresh_hint(False)

    def _run_async(self, fn, on_ok, on_err=None) -> None:
        if self._worker and self._worker.is_alive():
            return
        self._worker = Worker(fn)
        self._worker.finished_ok.connect(on_ok)
        if on_err:
            self._worker.finished_err.connect(on_err)
        self._worker.start()

    def on_ping(self) -> None:
        s = self.ui_to_settings()

        def job() -> dict[str, Any]:
            return ollama_health(s)

        def ok(h: dict[str, Any]) -> None:
            if h.get("ok"):
                ready = h.get("llm_ready") and h.get("vlm_ready")
                self.lbl_ollama.setText(
                    "Ollama ✓" if ready else "Ollama частично (проверь модели)"
                )
                self.lbl_ollama.setStyleSheet("color: #3dd68c" if h.get("ok") else "")
            else:
                self.lbl_ollama.setText(f"Ollama ✗ {h.get('error', '')[:60]}")
                self.lbl_ollama.setStyleSheet("color: #f87171")

        self._run_async(job, ok)

    def refresh_hint(self, with_vision: bool) -> None:
        s = self.ui_to_settings()

        def job() -> dict[str, Any]:
            return build_hint(s, use_vision=with_vision and s.enable_vision)

        def ok(data: dict[str, Any]) -> None:
            ev = data.get("event") or {}
            self.lbl_context.setText(f"{ev.get('app', '?')} | {ev.get('window_title', '—')}")
            self.txt_hint.setPlainText(data.get("text", ""))
            self.lbl_meta.setText(
                f"[{data.get('step_id')}] conf={data.get('confidence')} — {data.get('reason', '')}"
            )

        self._run_async(job, ok, lambda e: self.lbl_meta.setText(f"Ошибка: {e}"))

    def on_next(self) -> None:
        s = self.ui_to_settings()

        def job() -> dict[str, Any]:
            return hotkey_next(s)

        def ok(data: dict[str, Any]) -> None:
            self.txt_hint.setPlainText(data.get("text", ""))

        self._run_async(job, ok)

    def send_chat(self) -> None:
        text = self.ed_chat.text().strip()
        if not text:
            return
        self.ed_chat.clear()
        self.txt_chat_log.append(f"\n\n**Вы:** {text}\n")
        s = self.ui_to_settings()
        shot = self._last_shot

        def job() -> str:
            return chat_reply(s, text, screenshot=shot)

        def ok(reply: str) -> None:
            self.txt_chat_log.append(f"**Наставник:**\n{reply}")
            self._last_shot = None
            self.lbl_shot.setText("Скриншот: использован / сброшен")

        def err(msg: str) -> None:
            self.txt_chat_log.append(f"[ошибка] {msg}")

        self._run_async(job, ok, err)

    def setup_poll(self) -> None:
        if self.cb_poll.isChecked():
            self._poll.start(4000)
        else:
            self._poll.stop()


def run_desktop() -> int:
    try:
        import PySide6  # noqa: F401
    except ImportError:
        print("Установи Qt: pip install PySide6", file=sys.stderr)
        print("  или: ./scripts/setup_desktop_app.sh", file=sys.stderr)
        return 1
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = CopilotWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(run_desktop())