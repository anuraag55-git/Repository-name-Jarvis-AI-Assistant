"""
gui/ui_controller.py — Thread-Safe GUI Controller & Qt Signal Bridge

Provides global helper functions for background worker threads (JarvisEngine, TaskAgent)
to safely update the GUI using Qt Signals and Slots across threads without QObject warnings.
"""

from PySide6.QtCore import QObject, Signal, Qt

current_ui = None


class UIBridge(QObject):
    signal_idle = Signal()
    signal_listening = Signal()
    signal_thinking = Signal()
    signal_observing = Signal()
    signal_planning = Signal()
    signal_acting = Signal()
    signal_verifying = Signal()
    signal_success = Signal(str)
    signal_error = Signal(str)
    signal_speaking = Signal()
    signal_user = Signal(str)
    signal_jarvis = Signal(str)
    signal_task_progress = Signal(str, list)
    signal_show_gui = Signal()
    signal_hide_gui = Signal()


bridge = UIBridge()


def set_dashboard(widget):
    global current_ui
    current_ui = widget

    # Connect bridge signals to widget main thread slots safely
    if current_ui:
        bridge.signal_idle.connect(_on_idle, Qt.QueuedConnection)
        bridge.signal_listening.connect(_on_listening, Qt.QueuedConnection)
        bridge.signal_thinking.connect(_on_thinking, Qt.QueuedConnection)
        bridge.signal_observing.connect(_on_observing, Qt.QueuedConnection)
        bridge.signal_planning.connect(_on_planning, Qt.QueuedConnection)
        bridge.signal_acting.connect(_on_acting, Qt.QueuedConnection)
        bridge.signal_verifying.connect(_on_verifying, Qt.QueuedConnection)
        bridge.signal_success.connect(_on_success, Qt.QueuedConnection)
        bridge.signal_error.connect(_on_error, Qt.QueuedConnection)
        bridge.signal_speaking.connect(_on_speaking, Qt.QueuedConnection)
        bridge.signal_user.connect(_on_user, Qt.QueuedConnection)
        bridge.signal_jarvis.connect(_on_jarvis, Qt.QueuedConnection)
        bridge.signal_task_progress.connect(_on_task_progress, Qt.QueuedConnection)
        bridge.signal_show_gui.connect(_on_show_gui, Qt.QueuedConnection)
        bridge.signal_hide_gui.connect(_on_hide_gui, Qt.QueuedConnection)


# -------------------------------------------------------------
# MAIN THREAD SLOT HANDLERS
# -------------------------------------------------------------

def _on_idle():
    if current_ui:
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_idle()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Idle")


def _on_listening():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_listening()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Listening...")


def _on_thinking():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_thinking()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Thinking...")


def _on_observing():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_observing()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Observing screen...")


def _on_planning():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_planning()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Planning task steps...")


def _on_acting():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_acting()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Executing action...")


def _on_verifying():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_verifying()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Verifying action...")


def _on_success(text):
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_success()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Success")
        if text:
            _on_jarvis(text)


def _on_error(text):
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_error()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Error")
        if text:
            _on_jarvis(text)


def _on_speaking():
    if current_ui:
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()
        if hasattr(current_ui, "orb"):
            current_ui.orb.set_speaking()
        if hasattr(current_ui, "set_status"):
            current_ui.set_status("Speaking...")


def _on_user(text):
    if current_ui:
        if hasattr(current_ui, "add_user_message"):
            current_ui.add_user_message(text)
        elif hasattr(current_ui, "set_user_text"):
            current_ui.set_user_text(text)


def _on_jarvis(text):
    if current_ui:
        if hasattr(current_ui, "add_jarvis_message"):
            current_ui.add_jarvis_message(text)
        elif hasattr(current_ui, "set_jarvis_text"):
            current_ui.set_jarvis_text(text)


def _on_task_progress(task_title, steps):
    if current_ui:
        if hasattr(current_ui, "update_task_progress"):
            current_ui.update_task_progress(task_title, steps)


def _on_show_gui():
    if current_ui:
        current_ui.show()
        if hasattr(current_ui, "raise_"):
            current_ui.raise_()
        if hasattr(current_ui, "activateWindow"):
            current_ui.activateWindow()
        if hasattr(current_ui, "fade_in"):
            current_ui.fade_in()


def _on_hide_gui():
    if current_ui:
        if hasattr(current_ui, "hide"):
            current_ui.hide()


# -------------------------------------------------------------
# PUBLIC HELPER FUNCTIONS (CALLABLE FROM ANY WORKER THREAD)
# -------------------------------------------------------------

def idle():
    bridge.signal_idle.emit()


def listening():
    bridge.signal_listening.emit()


def thinking():
    bridge.signal_thinking.emit()


def observing():
    bridge.signal_observing.emit()


def planning():
    bridge.signal_planning.emit()


def acting():
    bridge.signal_acting.emit()


def verifying():
    bridge.signal_verifying.emit()


def success(text="Task completed successfully."):
    bridge.signal_success.emit(text)


def error(text="An error occurred."):
    bridge.signal_error.emit(text)


def speaking():
    bridge.signal_speaking.emit()


def user(text):
    bridge.signal_user.emit(text)


def jarvis(text):
    bridge.signal_jarvis.emit(text)


def update_task_progress(task_title: str, steps: list):
    bridge.signal_task_progress.emit(task_title, steps)


def show_gui():
    bridge.signal_show_gui.emit()


def hide_gui():
    bridge.signal_hide_gui.emit()