"""
gui/main_window.py — Main Window Manager for Jarvis Holographic HUD

Initializes full-screen transparent desktop window and registers it with ui_controller.py.
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QGuiApplication

from gui.floating_dock import FloatingDock
from gui.ui_controller import set_dashboard


class MainWindow:

    def __init__(self):
        self.window = FloatingDock()
        set_dashboard(self.window)

    def show(self):
        self.window.show()


def run():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()