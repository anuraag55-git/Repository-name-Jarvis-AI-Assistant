from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QApplication
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

from gui.orb import Orb


class FloatingWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Jarvis")

        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(280, 180)

        self.setStyleSheet("""
            QWidget{
                background:transparent;
                color:white;
                font-family:Segoe UI;
            }

            QLabel{
                background:transparent;
            }
        """)

        layout = QVBoxLayout(self)

        layout.setSpacing(4)

        layout.setContentsMargins(15,10,15,10)
        self.orb = Orb()

        self.status = QLabel("Idle")

        self.status.setAlignment(Qt.AlignCenter)

        self.status.setStyleSheet("""
            font-size:13px;
font-weight:600;
letter-spacing:1px;
color:#72B8FF;
            color:#58A6FF;
        """)

        self.message = QLabel("Say 'Jarvis'")

        self.message.setAlignment(Qt.AlignCenter)

        self.message.setWordWrap(True)

        self.message.setStyleSheet("""
            ffont-size:14px;
font-weight:500;
color:white;
            color:white;
        """)

        layout.addStretch()

        layout.addWidget(
            self.orb,
            alignment=Qt.AlignCenter
        )

        layout.addWidget(self.status)

        layout.addWidget(self.message)

        layout.addStretch()

        self.move_bottom()

    # -----------------------------

    def move_bottom(self):

        screen = (
            QGuiApplication.primaryScreen()
            .availableGeometry()
        )

        x = (
            screen.width() - self.width()
        ) // 2

        y = screen.height() - self.height() - 15

        self.move(x, y)

    # -----------------------------

    def set_status(self, text):

        self.status.setText(text)

    def set_user_text(self, text):

        self.message.setText(text)

    def set_jarvis_text(self, text):

        self.message.setText(text)