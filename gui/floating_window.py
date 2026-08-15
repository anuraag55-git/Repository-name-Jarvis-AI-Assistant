import sys

from PySide6.QtWidgets import QApplication, QMainWindow

from gui.dashboard import Dashboard
from gui.ui_controller import set_dashboard


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("JARVIS")

        self.resize(1200, 750)

        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QMainWindow{
                background-color:#070B14;
            }
        """)

        # Dashboard
        self.dashboard = Dashboard()

        self.setCentralWidget(self.dashboard)

        # Give backend access
        set_dashboard(self.dashboard)


def run():

    app = QApplication(sys.argv)

    window = MainWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    run()