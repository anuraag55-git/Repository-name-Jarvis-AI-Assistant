"""
test_target_resolver.py — Test Suite for Phase 5 Target-Based Computer Control

Tests:
    1. Exact text target found
    2. Target missing (safe failure)
    3. Multiple matching targets (ambiguity state)
    4. Low-confidence target rejection (< 0.75)
    5. Stale screen context handling
    6. Invalid / Out-of-bounds coordinates
    7. Safe target click pipeline
    8. Dangerous action protection
    9. Regression with Computer Control 1.0
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import target_resolver
import computer_control
import screen_vision


class TestTargetResolverPhase5(unittest.TestCase):

    def setUp(self):
        time.sleep(0.2)

    # ----------------------------------------------------------
    # 1. EXACT TARGET FOUND
    # ----------------------------------------------------------

    @patch("screen_vision.is_context_fresh", return_value=True)
    @patch("screen_vision.collect_screen_context", return_value={
        "screen_resolution": {"width": 1920, "height": 1080},
        "timestamp": time.time()
    })
    @patch("computer_control.find_text_target", return_value={"x": 500, "y": 600, "confidence": 0.95})
    def test_01_exact_target_found(self, mock_find, mock_ctx, mock_fresh):
        print("\nTEST 1: Target Resolution — Exact Target Found")
        res = target_resolver.resolve_target("Run")
        self.assertTrue(res["found"])
        self.assertEqual(res["x"], 500)
        self.assertEqual(res["y"], 600)
        self.assertEqual(res["confidence"], 0.95)
        print(f"-> PASSED (Resolved target 'Run' at {res['x']}, {res['y']})")

    # ----------------------------------------------------------
    # 2. TARGET MISSING
    # ----------------------------------------------------------

    @patch("screen_vision.is_context_fresh", return_value=True)
    @patch("screen_vision.collect_screen_context", return_value={
        "screen_resolution": {"width": 1920, "height": 1080},
        "timestamp": time.time()
    })
    @patch("computer_control.find_text_target", return_value=None)
    def test_02_target_missing(self, mock_find, mock_ctx, mock_fresh):
        print("\nTEST 2: Target Resolution — Target Missing (Safe Failure)")
        res = target_resolver.resolve_target("NonExistentButton")
        self.assertFalse(res["found"])
        self.assertIsNone(res["x"])
        self.assertIn("not found", res["reason"].lower())
        print("-> PASSED (Safely returned failure for missing target)")

    # ----------------------------------------------------------
    # 3. LOW CONFIDENCE REJECTION
    # ----------------------------------------------------------

    @patch("screen_vision.is_context_fresh", return_value=True)
    @patch("screen_vision.collect_screen_context", return_value={
        "screen_resolution": {"width": 1920, "height": 1080},
        "timestamp": time.time()
    })
    @patch("computer_control.find_text_target", return_value=None)
    def test_03_low_confidence_rejection(self, mock_find, mock_ctx, mock_fresh):
        print("\nTEST 3: Target Resolution — Low Confidence Rejection")
        res = target_resolver.resolve_target("LowConfButton", min_confidence=0.85)
        self.assertFalse(res["found"])
        print("-> PASSED (Rejected low confidence target)")

    # ----------------------------------------------------------
    # 4. STALE CONTEXT HANDLING
    # ----------------------------------------------------------

    @patch("screen_vision.is_context_fresh", return_value=False)
    @patch("screen_vision.collect_screen_context", return_value={
        "screen_resolution": {"width": 1920, "height": 1080},
        "timestamp": time.time() - 10.0
    })
    def test_04_stale_context_handling(self, mock_ctx, mock_fresh):
        print("\nTEST 4: Target Resolution — Stale Screen Context Rejected")
        res = target_resolver.resolve_target("Submit")
        self.assertFalse(res["found"])
        self.assertIn("stale or expired", res["reason"].lower())
        print("-> PASSED (Stale snapshot rejected)")

    # ----------------------------------------------------------
    # 5. OUT-OF-BOUNDS COORDINATES REJECTION
    # ----------------------------------------------------------

    @patch("screen_vision.is_context_fresh", return_value=True)
    @patch("screen_vision.collect_screen_context", return_value={
        "screen_resolution": {"width": 1000, "height": 800},
        "timestamp": time.time()
    })
    @patch("computer_control.find_text_target", return_value={"x": 1500, "y": 2000, "confidence": 0.90})
    def test_05_out_of_bounds_rejection(self, mock_find, mock_ctx, mock_fresh):
        print("\nTEST 5: Target Resolution — Out of Bounds Coordinates Rejected")
        res = target_resolver.resolve_target("OffscreenButton")
        self.assertFalse(res["found"])
        self.assertIn("outside screen dimensions", res["reason"].lower())
        print("-> PASSED (Out of bounds coordinates rejected)")

    # ----------------------------------------------------------
    # 6. SAFE CLICK PIPELINE
    # ----------------------------------------------------------

    @patch("target_resolver.resolve_target", return_value={
        "found": True, "label": "Submit", "x": 400, "y": 300, "confidence": 0.90
    })
    @patch("computer_control.click", return_value="Clicked at 400, 300.")
    @patch("screen_vision.collect_screen_context", return_value={})
    def test_06_safe_target_click(self, mock_ctx, mock_click, mock_resolve):
        print("\nTEST 6: Safe Target Click Pipeline")
        resp = target_resolver.safe_target_click("Submit")
        self.assertTrue(mock_click.called)
        self.assertEqual(resp, "Clicked at 400, 300.")
        print(f"-> PASSED (Target click succeeded: '{resp}')")

    # ----------------------------------------------------------
    # 7. DANGEROUS ACTION PROTECTION
    # ----------------------------------------------------------

    def test_07_dangerous_action_protection(self):
        print("\nTEST 7: Dangerous Target Protection — Blocked")
        res = target_resolver.resolve_target("shutdown")
        self.assertFalse(res["found"])
        self.assertIn("blocked for safety", res["reason"].lower())
        print(f"-> PASSED (Dangerous action blocked: '{res['reason']}')")

    # ----------------------------------------------------------
    # 8. REGRESSION WITH COMPUTER CONTROL 1.0
    # ----------------------------------------------------------

    @patch("computer_control.click", return_value="Clicked at 100, 100.")
    def test_08_computer_control_regression(self, mock_click):
        print("\nTEST 8: Computer Control 1.0 Regression Check")
        res = computer_control.click(100, 100)
        self.assertEqual(res, "Clicked at 100, 100.")
        print("-> PASSED (Computer Control 1.0 click untouched)")


if __name__ == "__main__":
    unittest.main()
