from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QGraphicsDropShadowEffect
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from gui.orb import Orb


class FloatingDock(QWidget):

    def __init__(self):
        super().__init__()

        self.setFixedSize(420, 250)

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        container = QWidget(self)

        container.setGeometry(0, 0, 420, 250)

        container.setStyleSheet("""
            QWidget{
                background:rgba(18,25,38,210);
                border:1px solid rgba(255,255,255,25);
                border-radius:30px;
            }
        """)

        shadow = QGraphicsDropShadowEffect()

        shadow.setBlurRadius(50)

        shadow.setColor(QColor(0,170,255,140))

        shadow.setOffset(0)

        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)

        layout.setSpacing(15)

        layout.setContentsMargins(20,20,20,20)

        self.orb = Orb()

        layout.addWidget(
            self.orb,
            alignment=Qt.AlignCenter
        )

        self.status = QLabel("Idle")

        self.status.setAlignment(Qt.AlignCenter)

        self.status.setStyleSheet("""
            color:white;
            font-size:22px;
            font-weight:600;
            background:transparent;
        """)

        layout.addWidget(self.status)

        self.response = QLabel("Say 'Jarvis'")

        self.response.setAlignment(Qt.AlignCenter)

        self.response.setWordWrap(True)

        self.response.setStyleSheet("""
            color:#8DBEFF;
            font-size:15px;
            background:transparent;
        """)

        layout.addWidget(self.response)

    # ----------------------------

    def set_status(self, text):

        self.status.setText(text)

    def set_user_text(self, text):

        pass

    def set_jarvis_text(self, text):

        self.response.setText(text)