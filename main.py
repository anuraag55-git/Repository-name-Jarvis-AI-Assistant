import os
import sys
import threading
import time
import traceback
from datetime import datetime

# =========================================================
# ABSOLUTE PROJECT ROOT RESOLUTION & ENVIRONMENT SETUP
# =========================================================

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)
LOG_FILE = os.path.join(DATA_DIR, "jarvis_startup.log")


class SafeStreamLogger:
    """Redirects sys.stdout and sys.stderr to log file safely under pythonw.exe."""

    def __init__(self, log_filepath, original_stream=None):
        self.log_filepath = log_filepath
        self.original_stream = original_stream

    def write(self, message):
        if not message:
            return
        if self.original_stream and hasattr(self.original_stream, "write"):
            try:
                self.original_stream.write(message)
            except Exception:
                pass
        try:
            with open(self.log_filepath, "a", encoding="utf-8") as f:
                f.write(message)
        except Exception:
            pass

    def flush(self):
        if self.original_stream and hasattr(self.original_stream, "flush"):
            try:
                self.original_stream.flush()
            except Exception:
                pass


sys.stdout = SafeStreamLogger(LOG_FILE, sys.stdout)
sys.stderr = SafeStreamLogger(LOG_FILE, sys.stderr)


def log_event(message: str):
    """Writes a timestamped diagnostic entry to data/jarvis_startup.log."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] {message}"
    print(entry)


def load_env_file() -> bool:
    """Loads environment variables from project root .env file."""
    env_path = os.path.join(PROJECT_ROOT, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, val = line.split("=", 1)
                        os.environ.setdefault(key.strip(), val.strip().strip("'\""))
            return True
        except Exception as e:
            log_event(f"Error loading .env file: {e}")
            return False
    return False
load_env_file()

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Signal, QObject

from speech import Speaker
from listener import Listener
from commands import execute
import wake_word
from single_instance import SingleInstanceLock

from gui.main_window import MainWindow
from gui.system_tray import JarvisSystemTray
from gui.ui_controller import (
    listening,
    thinking,
    speaking,
    idle,
    user,
    jarvis,
    error,
    show_gui,
    hide_gui
)



# =========================================================
# QT SIGNALS
# =========================================================

class JarvisSignals(QObject):
    quit_app = Signal()


# =========================================================
# JARVIS WAKE SERVICE ENGINE
# =========================================================

class JarvisEngine(threading.Thread):

    def __init__(self):
        super().__init__(daemon=True)

        self.listener = None
        self.speaker = None

        self.running = True
        self.awake = False
        self.wake_word_enabled = True

        self.last_command = None
        self.last_active = time.time()
        self.WAKE_TIMEOUT = 25

        self.signals = JarvisSignals()

    def get_listener(self):
        if self.listener is None:
            log_event("[MIC_INITIALIZING] Initializing microphone and Whisper model...")
            self.listener = Listener()
            log_event("[MIC_READY] Microphone and speech engine ready.")
        return self.listener

    def get_speaker(self):
        if self.speaker is None:
            log_event("Loading Speaker (edge-tts / pygame)...")
            self.speaker = Speaker()
        return self.speaker

    def speak(self, text):
        if not text:
            return
        jarvis(text)
        speaking()
        self.get_speaker().speak(text)
        idle()

    def stop(self):
        self.running = False
        if self.listener:
            try:
                self.listener.stop()
            except Exception:
                pass

    def sleep_jarvis(self):
        """Transitions Jarvis UI into hidden sleep state while retaining background wake service."""
        log_event("[SLEEP] Entering background sleep mode.")
        self.awake = False
        hide_gui()
        idle()
        log_event("[RETURNING_TO_WAKE] Returning to background wake word listening.")
        log_event("[WAITING_FOR_WAKE] Listening quietly for wake word...")

    def wake_jarvis(self):
        """Activates assistant UI and transitions into active command listening state."""
        log_event("[WAKE_DETECTED] Assistant activated.")
        show_gui()
        log_event("[GUI_SHOWN] Assistant UI displayed.")
        log_event("[COMMAND_LISTENING] Listening for user command...")
        self.awake = True
        self.last_active = time.time()
        listening()

    def run(self):
        log_event("[WAKE_SERVICE_STARTED] Jarvis background wake service thread running.")

        # Ensure microphone listener is loaded safely with recovery backoff
        mic_init_errors = 0
        while self.running and self.listener is None:
            try:
                self.get_listener()
            except Exception as e:
                mic_init_errors += 1
                backoff = min(1.0 * (1.5 ** (mic_init_errors - 1)), 5.0)
                log_event(f"[MIC_ERROR] Failed to initialize microphone (attempt {mic_init_errors}): {e}. Retrying in {backoff:.1f}s...")
                time.sleep(backoff)

        log_event("[WAITING_FOR_WAKE] Listening quietly for wake word...")

        mic_error_count = 0

        while self.running:
            try:
                # If not awake, listen quietly for wake word
                if not self.awake:
                    try:
                        command = self.get_listener().listen()
                        mic_error_count = 0
                    except Exception as mic_err:
                        mic_error_count += 1
                        backoff = min(1.0 * (1.5 ** (mic_error_count - 1)), 5.0)
                        log_event(f"[MIC_ERROR] Microphone Error (attempt {mic_error_count}): {mic_err}. Retrying in {backoff:.1f}s...")
                        error("Microphone unavailable")
                        time.sleep(backoff)
                        continue

                    if not command:
                        continue

                    command = command.lower().strip()

                    if not self.wake_word_enabled:
                        continue

                    if wake_word.is_wake_word(command):
                        log_event(f"[WAKE_DETECTED] Wake word detected in input: '{command}'")
                        show_gui()
                        log_event("[GUI_SHOWN] Assistant UI displayed.")
                        self.awake = True
                        self.last_active = time.time()
                        user(command)
                        listening()

                        extracted = wake_word.extract_command_after_wake(command)
                        if not extracted:
                            log_event("[COMMAND_LISTENING] Wake word recognized without inline command. Prompting user...")
                            self.speak("Yes?")
                            continue
                        else:
                            command = extracted
                    else:
                        continue

                # If awake, listen for command or process extracted inline command
                else:
                    if 'command' not in locals() or command is None or command == "":
                        try:
                            command = self.get_listener().listen()
                            mic_error_count = 0
                        except Exception as mic_err:
                            mic_error_count += 1
                            backoff = min(1.0 * (1.5 ** (mic_error_count - 1)), 5.0)
                            log_event(f"[MIC_ERROR] Microphone Error (attempt {mic_error_count}): {mic_err}. Retrying in {backoff:.1f}s...")
                            error("Microphone unavailable")
                            time.sleep(backoff)
                            continue

                        if not command:
                            if time.time() - self.last_active > self.WAKE_TIMEOUT:
                                self.sleep_jarvis()
                                command = None
                            continue

                        command = command.lower().strip()

                log_event(f"[COMMAND_LISTENING] Processing command: '{command}'")
                user(command)
                self.last_active = time.time()

                # SLEEP / HIDE COMMANDS
                if command in ["sleep", "sleep jarvis", "hide", "hide jarvis", "go to sleep", "go to sleep jarvis"]:
                    self.speak("Going to sleep.")
                    self.sleep_jarvis()
                    command = None
                    continue

                # EXIT COMMANDS
                if command in ["exit", "quit", "bye", "goodbye", "close jarvis", "stop jarvis", "exit jarvis"]:
                    self.speak("Goodbye.")
                    log_event("[EXIT] Exit command received. Terminating Jarvis background wake service.")
                    self.stop()
                    self.signals.quit_app.emit()
                    return

                # EXECUTE COMMAND
                thinking()
                try:
                    if self.last_command == "open_folder":
                        resp = execute("open folder " + command)
                        self.last_command = None
                    else:
                        resp = execute(command)
                except Exception as api_err:
                    log_event(f"[JarvisEngine] API/Execution Error: {api_err}")
                    self.speak("I'm having trouble reaching my AI service right now.")
                    self.sleep_jarvis()
                    command = None
                    continue

                if resp == "Which folder should I open?":
                    self.last_command = "open_folder"

                if resp == "exit":
                    self.speak("Goodbye.")
                    log_event("[EXIT] Exit requested by command handler. Terminating Jarvis.")
                    self.stop()
                    self.signals.quit_app.emit()
                    return

                self.speak(resp)
                log_event("[COMMAND_COMPLETED] Command execution completed successfully.")
                self.sleep_jarvis()
                command = None

            except Exception as e:
                log_event(f"Jarvis Engine Loop Error: {e}\n{traceback.format_exc()}")
                if not self.running:
                    return
                idle()
                time.sleep(0.5)


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

def main():
    log_event("[STARTUP] ========== Starting Jarvis Background Wake Service ==========")
    log_event(f"Python Executable: {sys.executable}")
    log_event(f"Project Root: {PROJECT_ROOT}")
    log_event(f"Current Working Directory: {os.getcwd()}")
    env_loaded = load_env_file()
    log_event(f"Environment (.env) Loaded: {env_loaded}")

    try:
        app = QApplication(sys.argv)
        log_event("QApplication initialized successfully.")
    except Exception as e:
        log_event(f"CRITICAL: Failed to initialize QApplication: {e}\n{traceback.format_exc()}")
        sys.exit(1)

    # SINGLE INSTANCE PROCESS LOCK
    lock = SingleInstanceLock()
    if not lock.acquire():
        log_event("[Jarvis] Another instance of Jarvis is already running. Exiting duplicate process.")
        sys.exit(0)

    log_event("SingleInstanceLock acquired successfully.")

    try:
        window = MainWindow()
        # Keep window hidden initially during background wake service startup
        log_event("MainWindow initialized (hidden in background wake mode).")

        engine = JarvisEngine()
        engine.signals.quit_app.connect(app.quit)
        log_event("JarvisEngine thread created.")

        # SYSTEM TRAY ICON (Keep strong reference in tray variable)
        tray = JarvisSystemTray(window.window, engine)
        tray.show()
        log_event("JarvisSystemTray initialized and shown in system tray.")

        engine.start()
        log_event("[WAKE_SERVICE_STARTED] Persistent background wake service running.")

        exit_code = app.exec()
        log_event(f"QApplication event loop finished with code: {exit_code}")

        engine.stop()
        lock.release()
        log_event("[EXIT] SingleInstanceLock released. Shutdown complete.")
        sys.exit(exit_code)

    except Exception as err:
        log_event(f"CRITICAL UNCAUGHT ERROR in main: {err}\n{traceback.format_exc()}")
        lock.release()
        sys.exit(1)


if __name__ == "__main__":
    main()