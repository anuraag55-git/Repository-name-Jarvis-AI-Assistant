"""
test_advanced_screen_intelligence.py — Test Suite for Phase 4 Advanced Screen Intelligence

Tests:
    1. Active application & window title detection
    2. Enriched OCR context collection (app, title, resolution, text, useful_ui_text, confidence_info, timestamp)
    3. Empty OCR handling & explicit uncertainty state (is_uncertain = True)
    4. Stale / expired context freshness validation (is_context_fresh)
    5. Confidence handling & low-confidence target rejection
    6. Pre-action screen observation interface (observe_screen_before_action)
    7. Integration with task_execution.py for pre-action verification
    8. Regression tests for Screen 1.0/1.1 and Screen Vision queries
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import screen_vision
import task_execution
import computer_control
import commands


class TestAdvancedScreenIntelligencePhase4(unittest.TestCase):

    def setUp(self):
        time.sleep(0.3)

    # ----------------------------------------------------------
    # 1. ACTIVE APPLICATION & WINDOW DETECTION
    # ----------------------------------------------------------

    def test_01_active_application_and_window_detection(self):
        print("\nTEST 1: Active Application & Window Detection")
        title, app_name = screen_vision.get_active_application_info()
        self.assertIsInstance(title, str)
        self.assertIsInstance(app_name, str)
        self.assertTrue(len(title) > 0)
        self.assertTrue(len(app_name) > 0)
        print(f"-> PASSED (Active App: '{app_name}', Window: '{title}')")

    # ----------------------------------------------------------
    # 2. ENRICHED OCR CONTEXT COLLECTION
    # ----------------------------------------------------------

    @patch("screen_ocr.extract_ocr_data")
    def test_02_enriched_ocr_context_collection(self, mock_ocr):
        print("\nTEST 2: Enriched Structured Screen Context Collection")
        mock_ocr.return_value = {
            "text": "File Edit View Submit Cancel Settings Error: sample failed",
            "lines": [
                {"text": "File Edit View"},
                {"text": "Submit Cancel Settings"},
                {"text": "Error: sample failed"}
            ],
            "word_count": 9,
            "error": None
        }

        ctx = screen_vision.collect_screen_context()
        self.assertIn("application", ctx)
        self.assertIn("window_title", ctx)
        self.assertIn("screen_resolution", ctx)
        self.assertIn("ocr_text", ctx)
        self.assertIn("useful_ui_text", ctx)
        self.assertIn("confidence_info", ctx)
        self.assertIn("timestamp", ctx)

        self.assertGreater(len(ctx["useful_ui_text"]), 0)
        self.assertFalse(ctx["confidence_info"]["is_uncertain"])
        self.assertGreater(ctx["confidence_info"]["confidence_score"], 0.5)
        print(f"-> PASSED (Enriched context collected cleanly: {list(ctx.keys())})")

    # ----------------------------------------------------------
    # 3. EMPTY OCR & UNCERTAINTY STATE
    # ----------------------------------------------------------

    @patch("screen_ocr.extract_ocr_data", return_value={"text": "", "lines": [], "word_count": 0, "error": "No text detected"})
    def test_03_empty_ocr_uncertainty_state(self, mock_ocr):
        print("\nTEST 3: Empty OCR Handling & Uncertainty State")
        ctx = screen_vision.collect_screen_context()
        self.assertTrue(ctx["confidence_info"]["is_uncertain"])
        self.assertEqual(ctx["confidence_info"]["confidence_score"], 0.0)
        self.assertEqual(ctx["word_count"], 0)
        print("-> PASSED (Explicit uncertainty state returned when OCR is empty)")

    # ----------------------------------------------------------
    # 4. CONTEXT FRESHNESS VALIDATION
    # ----------------------------------------------------------

    def test_04_context_freshness_validation(self):
        print("\nTEST 4: Context Freshness Validation (is_context_fresh)")
        now_ctx = {"timestamp": time.time()}
        self.assertTrue(screen_vision.is_context_fresh(now_ctx, max_age=5.0))

        stale_ctx = {"timestamp": time.time() - 10.0}
        self.assertFalse(screen_vision.is_context_fresh(stale_ctx, max_age=5.0))
        print("-> PASSED (Freshness validation correctly identified stale snapshot)")

    # ----------------------------------------------------------
    # 5. PRE-ACTION SCREEN OBSERVATION INTERFACE
    # ----------------------------------------------------------

    @patch("computer_control.find_text_target", return_value={"x": 300, "y": 400, "confidence": 0.92})
    def test_05_pre_action_screen_observation_found(self, mock_target):
        print("\nTEST 5: Pre-Action Screen Observation — Target Found")
        obs = screen_vision.observe_screen_before_action(target_label="Submit")
        self.assertTrue(obs["target_found"])
        self.assertEqual(obs["target_coords"], (300, 400))
        self.assertGreater(obs["target_confidence"], 0.8)
        self.assertTrue(obs["is_fresh"])
        print(f"-> PASSED (Pre-action observation verified target: {obs['target_coords']})")

    @patch("computer_control.find_text_target", return_value=None)
    def test_06_pre_action_screen_observation_missing(self, mock_target):
        print("\nTEST 6: Pre-Action Screen Observation — Target Missing / Low Confidence")
        obs = screen_vision.observe_screen_before_action(target_label="MissingButton")
        self.assertFalse(obs["target_found"])
        self.assertIsNone(obs["target_coords"])
        self.assertTrue(obs["is_uncertain"])
        print("-> PASSED (Pre-action observation flagged missing target as uncertain)")

    # ----------------------------------------------------------
    # 6. TASK EXECUTION INTEGRATION WITH PRE-ACTION OBSERVATION
    # ----------------------------------------------------------

    @patch("screen_vision.observe_screen_before_action", return_value={
        "context": {}, "target_found": False, "target_confidence": 0.0,
        "target_coords": None, "is_uncertain": True, "is_fresh": True
    })
    def test_07_task_execution_pre_action_safeguard(self, mock_obs):
        print("\nTEST 7: Task Execution Pre-Action Safeguard — Aborts on Uncertain Observation")
        step = task_execution.TaskStep("click_text", target="UncertainButton")
        res = task_execution.execute_step(step)

        self.assertFalse(res["success"])
        self.assertTrue(res["requires_clarification"])
        self.assertIn("couldn't confidently locate", res["message"])
        print(f"-> PASSED (Task execution safely aborted and requested clarification: '{res['message']}')")

    # ----------------------------------------------------------
    # 7. REGRESSION TESTS WITH EXISTING SCREEN/VISION COMMANDS
    # ----------------------------------------------------------

    def test_08_screen_vision_command_regressions(self):
        print("\nTEST 8: Screen Vision Command Routing Regressions")
        resp = commands.execute("what is on my screen")
        self.assertIsNotNone(resp)

        resp_error = commands.execute("what does this error say")
        self.assertIsNotNone(resp_error)
        print("-> PASSED (Screen vision routing intact)")


if __name__ == "__main__":
    unittest.main()
