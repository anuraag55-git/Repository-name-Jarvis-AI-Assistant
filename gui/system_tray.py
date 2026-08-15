"""
gui/system_tray.py — Windows System Tray Icon & Context Menu Manager

Adds a lightweight system-tray presence in the Windows Notification Area:
    - Context Menu Options: Show/Hide, Toggle Wake Word, Start with Windows, Exit Jarvis
"""

from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor
from PySide6.QtCore import Qt

import startup_control


def create_default_tray_icon() -> QIcon:
    """Renders a custom cyan/blue energy icon for the Windows system tray."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)

    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.setBrush(QColor(0, 217, 255))
    p.setPen(Qt.NoPen)
    p.drawEllipse(4, 4, 24, 24)

    p.setBrush(QColor(10, 10, 20))
    p.drawEllipse(10, 10, 12, 12)
    p.end()

    return QIcon(pixmap)


class JarvisSystemTray(QSystemTrayIcon):

    def __init__(self, main_window, engine, parent=None):
        super().__init__(create_default_tray_icon(), parent)

        self.main_window = main_window
        self.engine = engine
        self.setToolTip("Jarvis Desktop AI Assistant")

        # Context Menu
        self.menu = QMenu()

        self.action_toggle_vis = self.menu.addAction("Show Jarvis")
        self.action_toggle_vis.triggered.connect(self._toggle_visibility)

        self.menu.addSeparator()

        self.action_wake_word = self.menu.addAction("Sleep / Wake Word On-Off")
        self.action_wake_word.setCheckable(True)
        self.action_wake_word.setChecked(getattr(engine, "wake_word_enabled", True))
        self.action_wake_word.triggered.connect(self._toggle_wake_word)

        self.action_autostart = self.menu.addAction("Start with Windows")
        self.action_autostart.setCheckable(True)
        self.action_autostart.setChecked(startup_control.is_autostart_enabled())
        self.action_autostart.triggered.connect(self._toggle_autostart)

        self.menu.addSeparator()

        self.action_exit = self.menu.addAction("Exit Jarvis")
        self.action_exit.triggered.connect(self._exit_jarvis)

        self.setContextMenu(self.menu)
        self.activated.connect(self._on_tray_activated)
        self.update_visibility_action()

    def update_visibility_action(self):
        if self.main_window and self.main_window.isVisible():
            self.action_toggle_vis.setText("Hide Jarvis")
        else:
            self.action_toggle_vis.setText("Show Jarvis")

    def _toggle_visibility(self):
        if self.main_window and self.main_window.isVisible():
            if self.engine and hasattr(self.engine, "sleep_jarvis"):
                self.engine.sleep_jarvis()
            else:
                self.main_window.hide()
        else:
            if self.engine and hasattr(self.engine, "wake_jarvis"):
                self.engine.wake_jarvis()
            else:
                if self.main_window:
                    self.main_window.show()
        self.update_visibility_action()

    def _toggle_wake_word(self, checked: bool):
        if self.engine:
            self.engine.wake_word_enabled = checked
            if not checked and hasattr(self.engine, "sleep_jarvis"):
                self.engine.sleep_jarvis()

    def _toggle_autostart(self, checked: bool):
        if checked:
            startup_control.enable_autostart()
        else:
            startup_control.disable_autostart()

    def _exit_jarvis(self):
        self.hide()
        if self.engine:
            self.engine.stop()
            if hasattr(self.engine, "signals"):
                self.engine.signals.quit_app.emit()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self._toggle_visibility()
