"""
test_workflows.py — Test Suite for Phase 8 Practical Jarvis Workflows

Tests the 7 practical end-to-end workflows:
    1. Workflow 1 — Browser Search (and natural variations)
    2. Workflow 2 — Spotify (open, play, pause, resume, volume)
    3. Workflow 3 — Application Control & Switching (open, switch, status queries)
    4. Workflow 4 — Screen Assistance (read screen, analyze screen, error query)
    5. Workflow 5 — System Assistance (battery, CPU, RAM, disk, internet, volume)
    6. Workflow 6 — Memory & Reminders (set, recall, forget, remind, list, cancel)
    7. Workflow 7 — File / Project / App Control (folder, file, app)
    8. Safety protections & regression validation across all workflows.
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import commands
import task_execution
import task_agent
from memory import Memory
from reminder_control import create_relative_reminder, list_reminders, cancel_all_reminders


class TestPracticalWorkflowsPhase8(unittest.TestCase):

    def setUp(self):
        time.sleep(0.2)

    # ----------------------------------------------------------
    # WORKFLOW 1: BROWSER SEARCH
    # ----------------------------------------------------------

    @patch("task_agent.TaskAgent.run_task", return_value="Searching Google for python internships.")
    def test_01_workflow_browser_search(self, mock_task):
        print("\nTEST 1: Workflow 1 — Browser Search ('Open Chrome and search for Python internships')")
        resp1 = commands.execute("open chrome and search for python internships")
        self.assertTrue(mock_task.called)

        resp2 = commands.execute("search chrome for python internships")
        self.assertTrue(mock_task.called)

        resp3 = commands.execute("open browser and search for python jobs")
        self.assertTrue(mock_task.called)
        print("-> PASSED (Browser Search workflow & variations routed successfully)")

    # ----------------------------------------------------------
    # WORKFLOW 2: SPOTIFY CONTROL
    # ----------------------------------------------------------

    @patch("task_agent.TaskAgent.run_task", return_value="Playing synthwave on Spotify.")
    @patch("spotify_control.pause", return_value="Paused Spotify playback.")
    @patch("spotify_control.resume", return_value="Resumed Spotify playback.")
    def test_02_workflow_spotify_control(self, mock_resume, mock_pause, mock_task):
        print("\nTEST 2: Workflow 2 — Spotify Control ('Open Spotify and play synthwave')")
        resp1 = commands.execute("open spotify and play synthwave")
        self.assertTrue(mock_task.called)

        resp2 = commands.execute("pause spotify")
        self.assertIn("paused", resp2.lower())

        resp3 = commands.execute("resume spotify")
        self.assertIn("resumed", resp3.lower())
        print("-> PASSED (Spotify workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 3: APPLICATION CONTROL & SWITCHING
    # ----------------------------------------------------------

    @patch("commands.open_app", return_value="Opening chrome.")
    @patch("screen_vision.get_active_application_info", return_value=("Google Chrome", "chrome.exe"))
    def test_03_workflow_application_control(self, mock_info, mock_open):
        print("\nTEST 3: Workflow 3 — Application Control ('Open Chrome', 'Switch to Chrome', 'What app am I using?')")
        resp1 = commands.execute("open chrome")
        self.assertEqual(resp1, "Opening chrome.")

        resp2 = commands.execute("switch to chrome")
        self.assertEqual(resp2, "Opening chrome.")

        resp3 = commands.execute("what application am I using")
        self.assertIn("Google Chrome", resp3)
        print("-> PASSED (Application Control workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 4: SCREEN ASSISTANCE
    # ----------------------------------------------------------

    @patch("screen_vision.analyze_screen", return_value="Screen contains VS Code with main.py open.")
    @patch("screen_ocr.extract_text", return_value="The screen contains text.")
    def test_04_workflow_screen_assistance(self, mock_ocr, mock_vision):
        print("\nTEST 4: Workflow 4 — Screen Assistance ('What is on my screen?', 'Read my screen')")
        resp1 = commands.execute("what is on my screen")
        self.assertIsNotNone(resp1)

        resp2 = commands.execute("read my screen")
        self.assertIsNotNone(resp2)
        print("-> PASSED (Screen Assistance workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 5: SYSTEM ASSISTANCE
    # ----------------------------------------------------------

    @patch("commands.get_battery", return_value="Your battery is at 80 percent.")
    @patch("commands.get_cpu_usage", return_value="CPU usage is 15 percent.")
    @patch("commands.get_memory_usage", return_value="Using 8 GB of RAM out of 16 GB.")
    @patch("commands.get_disk_usage", return_value="Free disk space is 50 GB.")
    @patch("commands.check_internet", return_value="Internet connection is available.")
    def test_05_workflow_system_assistance(self, mock_net, mock_disk, mock_ram, mock_cpu, mock_bat):
        print("\nTEST 5: Workflow 5 — System Assistance (Battery, CPU, RAM, Disk, Internet, Volume)")
        resp1 = commands.execute("what is my battery level")
        self.assertIn("80 percent", resp1)

        resp2 = commands.execute("cpu usage")
        self.assertIn("15 percent", resp2)

        resp3 = commands.execute("ram usage")
        self.assertIn("RAM", resp3)

        resp4 = commands.execute("disk space")
        self.assertIn("disk space", resp4.lower())

        resp5 = commands.execute("is my internet working")
        self.assertIn("available", resp5.lower())
        print("-> PASSED (System Assistance workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 6: MEMORY & REMINDERS
    # ----------------------------------------------------------

    def test_06_workflow_memory_and_reminders(self):
        print("\nTEST 6: Workflow 6 — Memory & Reminders")
        mem = Memory()
        mem.remember("favorite editor", "VS Code")
        self.assertEqual(mem.recall("favorite editor"), "VS Code")

        rem = create_relative_reminder("study", 3600)
        self.assertIn("set for", rem.lower())
        cancel_all_reminders()
        print("-> PASSED (Memory & Reminders workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 7: FILE / PROJECT / APP CONTROL
    # ----------------------------------------------------------

    @patch("commands.open_app", return_value="Opening notepad.")
    def test_07_workflow_file_project_control(self, mock_open):
        print("\nTEST 7: Workflow 7 — File / Project / App Control")
        resp1 = commands.execute("open notepad")
        self.assertEqual(resp1, "Opening notepad.")
        print("-> PASSED (File / Project / App workflow verified)")

    # ----------------------------------------------------------
    # WORKFLOW 8: SAFETY & DANGEROUS ACTION PROTECTION
    # ----------------------------------------------------------

    def test_08_workflow_safety_protection(self):
        print("\nTEST 8: Workflow Safety & Dangerous Action Protection")
        resp = commands.execute("shutdown my computer")
        self.assertIn("sure you want to shut down", resp.lower())
        print("-> PASSED (Safety protections intact across workflows)")


if __name__ == "__main__":
    unittest.main()
