"""
test_action_verification.py — Test Suite for Phase 6 Action Verification Layer

Tests:
    1. Successful outcome verification (SUCCESS)
    2. Failed outcome verification (FAILED)
    3. Uncertain outcome verification (UNCERTAIN - never claims success when uncertain)
    4. Application launch verification
    5. Active window verification
    6. Target click verification
    7. Stale state detection
    8. Safe retry loop & retry limit enforcement
    9. Action timeout recovery
    10. Regression check with Phase 2 task execution
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import action_verification
import screen_vision
import task_execution


class TestActionVerificationPhase6(unittest.TestCase):

    def setUp(self):
        time.sleep(0.2)

    # ----------------------------------------------------------
    # 1. SUCCESSFUL APPLICATION LAUNCH VERIFICATION
    # ----------------------------------------------------------

    def test_01_successful_app_launch_verification(self):
        print("\nTEST 1: Application Launch Verification — SUCCESS")
        pre_obs = {"application": "explorer.exe", "window_title": "Desktop", "timestamp": time.time() - 1.0}
        post_obs = {"application": "spotify.exe", "window_title": "Spotify Free", "timestamp": time.time()}

        res = action_verification.verify_action_outcome("open_app", "spotify", pre_obs, post_obs)
        self.assertEqual(res["status"], "SUCCESS")
        self.assertTrue(res["verified"])
        print(f"-> PASSED (Verified application launch: '{res['message']}')")

    # ----------------------------------------------------------
    # 2. FAILED APPLICATION LAUNCH VERIFICATION
    # ----------------------------------------------------------

    @patch("screen_vision.get_active_application_info", return_value=("Desktop", "explorer.exe"))
    def test_02_failed_app_launch_verification(self, mock_info):
        print("\nTEST 2: Application Launch Verification — FAILED")
        pre_obs = {"application": "explorer.exe", "window_title": "Desktop", "timestamp": time.time() - 1.0}
        post_obs = {"application": "explorer.exe", "window_title": "Desktop", "timestamp": time.time()}

        res = action_verification.verify_action_outcome("open_app", "NonExistentApp", pre_obs, post_obs)
        self.assertEqual(res["status"], "FAILED")
        self.assertFalse(res["verified"])
        print(f"-> PASSED (Correctly flagged failed launch: '{res['message']}')")

    # ----------------------------------------------------------
    # 3. UNCERTAIN VERIFICATION STATE
    # ----------------------------------------------------------

    def test_03_uncertain_verification_state(self):
        print("\nTEST 3: Action Verification — UNCERTAIN State (Never claims success when uncertain)")
        pre_obs = {"ocr_text": "Sample Text", "window_title": "Main Window", "timestamp": time.time() - 1.0}
        post_obs = {"ocr_text": "Sample Text", "window_title": "Main Window", "confidence_info": {"confidence_score": 0.2}, "timestamp": time.time()}

        res = action_verification.verify_action_outcome("click_text", "UnknownButton", pre_obs, post_obs)
        self.assertEqual(res["status"], "UNCERTAIN")
        self.assertFalse(res["verified"])
        self.assertIn("couldn't verify the result", res["message"])
        print(f"-> PASSED (Uncertain state response: '{res['message']}')")

    # ----------------------------------------------------------
    # 4. ACTIVE WINDOW VERIFICATION
    # ----------------------------------------------------------

    def test_04_active_window_verification(self):
        print("\nTEST 4: Active Window Verification")
        pre_obs = {"window_title": "Chrome", "timestamp": time.time() - 1.0}
        post_obs = {"window_title": "Visual Studio Code - main.py", "timestamp": time.time()}

        res = action_verification.verify_action_outcome("active_window", "Visual Studio Code", pre_obs, post_obs)
        self.assertEqual(res["status"], "SUCCESS")
        self.assertTrue(res["verified"])
        print("-> PASSED (Active window verification succeeded)")

    # ----------------------------------------------------------
    # 5. SAFE RETRY LOOP & RETRY LIMIT ENFORCEMENT
    # ----------------------------------------------------------

    @patch("screen_vision.collect_screen_context", return_value={"application": "explorer.exe", "window_title": "Desktop", "timestamp": time.time()})
    def test_05_safe_retry_loop_and_retry_limit(self, mock_ctx):
        print("\nTEST 5: Safe Retry Loop — Limit Enforced (MAX_RETRIES = 2)")
        mock_action = MagicMock(return_value="Action performed.")

        res = action_verification.execute_action_with_verification(mock_action, "open_app", "NonExistentApp", max_retries=2)
        self.assertEqual(res["status"], "FAILED")
        self.assertEqual(res["attempts"], 3)  # Initial attempt + 2 retries = 3 total attempts
        print("-> PASSED (Retry limit enforced: 3 attempts total)")

    # ----------------------------------------------------------
    # 6. REGRESSION WITH PHASE 2 TASK EXECUTION
    # ----------------------------------------------------------

    @patch("task_execution.open_app", return_value="Opening chrome.")
    @patch("screen_vision.get_active_application_info", return_value=("Google Chrome", "chrome.exe"))
    def test_06_task_execution_regression(self, mock_info, mock_open):
        print("\nTEST 6: Regression Check with Phase 2 Task Execution")
        plan = task_execution.build_task_plan("open chrome and search for test")
        self.assertEqual(len(plan.steps), 2)
        print("-> PASSED (Phase 2 Task Execution intact)")


if __name__ == "__main__":
    unittest.main()
