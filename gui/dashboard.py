"""
gui/dashboard.py — Borderless Siri Floating Energy Presence (Final Polish)

Creates a borderless 380x110px transparent floating AI presence:
    - 100% borderless transparent container (zero rectangular boxes or dark borders)
    - Central 360x70px organic fluid energy ribbons widget (Orb)
    - Subtle top status prompt ("Listening...", "Thinking...", "Speaking...")
"""

from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt

from gui.orb import Orb
from gui.colors import (
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    HEX_CYAN
)


class Dashboard(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedSize(380, 110)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: transparent;
                border: none;
                color: {TEXT_PRIMARY};
                font-family: 'Segoe UI', 'Roboto', sans-serif;
            }}
            QLabel {{
                background: transparent;
                border: none;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Top Status Prompt
        self.status_label = QLabel("Listening...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(f"""
            font-size: 11px;
            font-weight: 500;
            color: {TEXT_SECONDARY};
            letter-spacing: 0.5px;
        """)
        layout.addWidget(self.status_label)

        # Center Fluid Energy Ribbons Orb
        self.orb = Orb()
        layout.addWidget(self.orb, alignment=Qt.AlignCenter)

    # -------------------------------------------------------------
    # UI CONTROLLER INTERFACE METHODS
    # -------------------------------------------------------------

    def set_status(self, text: str):
        self.status_label.setText(text)

    def fade_in(self):
        pass

    def fade_out(self):
        pass

    def add_user_message(self, text: str):
        self.status_label.setText(f'"{text}"')

    def add_jarvis_message(self, text: str):
        display_text = text if len(text) <= 42 else text[:39] + "..."
        self.status_label.setText(display_text)

    def set_user_text(self, text: str):
        self.add_user_message(text)

    def set_jarvis_text(self, text: str):
        self.add_jarvis_message(text)

    def update_task_progress(self, task_title: str, steps: list):
        if steps:
            last_step = steps[-1]
            self.status_label.setText(f"Working... ({last_step})")