from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QGraphicsOpacityEffect
)

from PySide6.QtCore import (
    Qt,
    QTimer,
    QPropertyAnimation,
    QEasingCurve
)

from PySide6.QtGui import QFont


class Overlay(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowFlags(

            Qt.FramelessWindowHint
            | Qt.Tool
            | Qt.WindowStaysOnTopHint

        )

        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(520,120)

        self.opacity = QGraphicsOpacityEffect()

        self.setGraphicsEffect(self.opacity)

        self.fade = QPropertyAnimation(
            self.opacity,
            b"opacity"
        )

        self.fade.setDuration(400)

        self.fade.setEasingCurve(
            QEasingCurve.OutCubic
        )

        self.layout = QVBoxLayout(self)

        self.layout.setContentsMargins(
            25,
            15,
            25,
            15
        )

        self.label = QLabel()

        self.label.setAlignment(Qt.AlignCenter)

        self.label.setWordWrap(True)

        self.label.setFont(
            QFont(
                "Segoe UI",
                15
            )
        )

        self.label.setStyleSheet("""

            QLabel{

                color:white;

                background:rgba(18,26,40,220);

                border-radius:18px;

                padding:18px;

                border:1px solid #2B3A55;

            }

        """)

        self.layout.addWidget(self.label)

        self.hide()

    # ----------------------------------------

    def show_message(self, text):

        self.label.setText(text)

        screen = (
            self.screen().availableGeometry()
        )

        self.adjustSize()

        x = (
            screen.width() - self.width()
        ) // 2

        y = (
            screen.height() - 260
        )

        self.move(x,y)

        self.show()

        self.fade.stop()

        self.fade.setStartValue(0)

        self.fade.setEndValue(1)

        self.fade.start()

        QTimer.singleShot(
            3000,
            self.hide_message
        )

    # ----------------------------------------

    def hide_message(self):

        self.fade.stop()

        self.fade.setStartValue(1)

        self.fade.setEndValue(0)

        self.fade.start()

        self.fade.finished.connect(
            self.hide
        )