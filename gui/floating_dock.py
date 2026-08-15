"""
gui/floating_dock.py — Siri-Style Floating Window Manager (Final Polish)

Positions a borderless 380x110px transparent window over the Windows desktop with smooth
QPropertyAnimation opacity fade transitions (fade-in when active, fade-down to 0.05 when idle).
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QGraphicsOpacityEffect
from PySide6.QtCore import Qt, QPropertyAnimation
from PySide6.QtGui import QGuiApplication

from gui.dashboard import Dashboard


class FloatingDock(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedSize(380, 110)
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        screen = QGuiApplication.primaryScreen().availableGeometry()
        x = (screen.width() - self.width()) // 2
        y = screen.height() - self.height() - 60
        self.move(x, y)

        # Smooth Opacity Fade Animations
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(1.0)

        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(350)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.dashboard = Dashboard(self)
        layout.addWidget(self.dashboard)

        # Expose sub-components for ui_controller
        self.orb = self.dashboard.orb

    def fade_in(self):
        self.fade_anim.stop()
        self.fade_anim.setStartValue(self.opacity_effect.opacity())
        self.fade_anim.setEndValue(1.0)
        self.fade_anim.start()

    def fade_out(self):
        self.fade_anim.stop()
        self.fade_anim.setStartValue(self.opacity_effect.opacity())
        self.fade_anim.setEndValue(0.05) # 거의 feedback 없이 visual smooth fade-out
        self.fade_anim.start()

    def set_status(self, text):
        self.dashboard.set_status(text)

    def set_user_text(self, text):
        self.dashboard.set_user_text(text)

    def set_jarvis_text(self, text):
        self.dashboard.set_jarvis_text(text)

    def add_jarvis_message(self, text):
        self.dashboard.add_jarvis_message(text)

    def add_user_message(self, text):
        self.dashboard.add_user_message(text)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and hasattr(self, "_drag_pos"):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def closeEvent(self, event):
        event.ignore()
        self.hide()