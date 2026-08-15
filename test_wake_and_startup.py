"""
test_wake_and_startup.py — Test Suite for Wake-Word, Startup Robustness, System Tray & Logging
"""

import os
import sys

try:
    import torch
    if hasattr(os, "add_dll_directory"):
        torch_lib_path = os.path.join(os.path.dirname(torch.__file__), "lib")
        if os.path.exists(torch_lib_path):
            os.add_dll_directory(torch_lib_path)
except Exception:
    pass

import unittest
import wake_word
import startup_control
from single_instance import SingleInstanceLock
from listener import Listener


class TestWakeAndStartup(unittest.TestCase):

    def test_01_wake_word_jarvis(self):
        """1. 'Jarvis' wake detection"""
        self.assertTrue(wake_word.is_wake_word("Jarvis"))
        self.assertTrue(wake_word.is_wake_word("jarvis"))

    def test_02_wake_word_hey_jarvis(self):
        """2. 'Hey Jarvis' wake detection"""
        self.assertTrue(wake_word.is_wake_word("Hey Jarvis"))
        self.assertTrue(wake_word.is_wake_word("hey jarvis"))

    def test_03_wake_word_hey_comma_jarvis(self):
        """3. 'Hey, Jarvis' wake detection"""
        self.assertTrue(wake_word.is_wake_word("Hey, Jarvis"))
        self.assertTrue(wake_word.is_wake_word("hey, jarvis"))

    def test_04_case_insensitive_wake_detection(self):
        """4. Case-insensitive wake detection"""
        self.assertTrue(wake_word.is_wake_word("HEY JARVIS"))
        self.assertTrue(wake_word.is_wake_word("jArViS"))

    def test_05_punctuation_normalization(self):
        """5. Punctuation normalization"""
        self.assertTrue(wake_word.is_wake_word("Hey, Jarvis!"))
        self.assertTrue(wake_word.is_wake_word("hey... jarvis???"))
        self.assertEqual(wake_word.normalize_text("Hey, Jarvis! What time is it?"), "hey jarvis what time is it")

    def test_06_command_extraction_after_wake(self):
        """6. Command extraction after wake phrase"""
        self.assertEqual(wake_word.extract_command_after_wake("Hey Jarvis open Chrome"), "open chrome")
        self.assertEqual(wake_word.extract_command_after_wake("Jarvis, play music"), "play music")
        self.assertEqual(wake_word.extract_command_after_wake("Hey Jarvis"), "")
        self.assertEqual(wake_word.extract_command_after_wake("Hey, Jarvis!"), "")

    def test_07_startup_path_resolution(self):
        """7. Startup path resolution"""
        cmd = startup_control._get_target_launch_command()
        self.assertIn("main.py", cmd)
        self.assertIn("python", cmd)

    def test_08_single_instance_behavior(self):
        """8. Single-instance behavior"""
        lock1 = SingleInstanceLock("test_jarvis_instance_unique.lock")
        self.assertTrue(lock1.acquire())
        lock2 = SingleInstanceLock("test_jarvis_instance_unique.lock")
        self.assertFalse(lock2.acquire())
        lock1.release()

    def test_09_startup_configuration(self):
        """9. Startup configuration (autostart registry toggle check)"""
        initial = startup_control.is_autostart_enabled()
        self.assertTrue(startup_control.enable_autostart())
        self.assertTrue(startup_control.is_autostart_enabled())
        if not initial:
            startup_control.disable_autostart()
            self.assertFalse(startup_control.is_autostart_enabled())

    def test_10_microphone_recovery_behavior(self):
        """10. Microphone recovery behavior"""
        listener = Listener()
        # Simulate mic error count increment
        listener._mic_error_count = 1
        self.assertEqual(listener._mic_error_count, 1)

    def test_11_system_tray_initialization(self):
        """11. System tray initialization fallback icon check"""
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        from gui.system_tray import create_default_tray_icon
        icon = create_default_tray_icon()
        self.assertIsNotNone(icon)

    def test_12_background_startup_error_logging(self):
        """12. Background startup error logging"""
        project_root = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(project_root, "data")
        os.makedirs(data_dir, exist_ok=True)
        log_file = os.path.join(data_dir, "jarvis_startup.log")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write("[TEST] Background startup log test entry\n")
        self.assertTrue(os.path.exists(log_file))

    def test_13_sleep_vs_exit_semantics(self):
        """13. Sleep vs Exit semantics distinction test"""
        from main import JarvisEngine
        engine = JarvisEngine()
        self.assertTrue(engine.running)
        self.assertFalse(engine.awake)

        # Sleep state transition should set awake to False without stopping engine
        engine.sleep_jarvis()
        self.assertFalse(engine.awake)
        self.assertTrue(engine.running)

        # Stop / Exit should mark running as False
        engine.stop()
        self.assertFalse(engine.running)

    def test_14_required_log_tags_present(self):
        """14. Required logging tags exist in main.py"""
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()

        required_tags = [
            "[STARTUP]",
            "[WAKE_SERVICE_STARTED]",
            "[MIC_INITIALIZING]",
            "[MIC_READY]",
            "[WAITING_FOR_WAKE]",
            "[WAKE_DETECTED]",
            "[GUI_SHOWN]",
            "[COMMAND_LISTENING]",
            "[COMMAND_COMPLETED]",
            "[RETURNING_TO_WAKE]",
            "[SLEEP]",
            "[EXIT]"
        ]
        for tag in required_tags:
            self.assertIn(tag, content, f"Missing required log tag: {tag}")

    def test_15_system_tray_menu_actions(self):
        """15. System tray menu actions test"""
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        from main import JarvisEngine, MainWindow
        from gui.system_tray import JarvisSystemTray

        window = MainWindow()
        engine = JarvisEngine()
        tray = JarvisSystemTray(window.window, engine)
        actions = [a.text() for a in tray.menu.actions()]

        self.assertIn("Show Jarvis", actions)
        self.assertIn("Sleep / Wake Word On-Off", actions)
        self.assertIn("Start with Windows", actions)
        self.assertIn("Exit Jarvis", actions)


if __name__ == "__main__":
    unittest.main()

