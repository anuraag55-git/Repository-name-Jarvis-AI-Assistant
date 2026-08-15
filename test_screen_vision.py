import sys
import os
import time
import unittest
from unittest.mock import patch, MagicMock

import screen_vision
import screen_ocr
import screen_control
import ai_brain
import commands


class TestScreenVision20(unittest.TestCase):

    def setUp(self):
        time.sleep(2.1)

    # ============================================================
    # 1. SCREEN CONTEXT COLLECTION & ACTIVE APP DETECTION
    # ============================================================

    def test_01_active_app_detection(self):
        print("\nTEST 1: Active Application & Window Detection")
        title, app = screen_vision.get_active_application_info()
        self.assertIsInstance(title, str)
        self.assertIsInstance(app, str)
        self.assertGreater(len(title), 0)
        self.assertGreater(len(app), 0)
        print(f"-> PASSED (Window: '{title}', App: '{app}')")

    def test_02_screen_context_collection(self):
        print("\nTEST 2: Screen Context Collection & Structuring")
        ctx = screen_vision.collect_screen_context()
        self.assertIsInstance(ctx, dict)
        self.assertIn("application", ctx)
        self.assertIn("window_title", ctx)
        self.assertIn("screen_resolution", ctx)
        self.assertIn("ocr_text", ctx)
        self.assertIn("word_count", ctx)
        self.assertIn("ocr_lines", ctx)
        self.assertIn("elements", ctx)

        formatted = screen_vision.format_context_for_llm(ctx)
        self.assertIn("Active Application:", formatted)
        self.assertIn("Screen Resolution:", formatted)
        print(f"-> PASSED (Collected context for app '{ctx['application']}': {ctx['word_count']} words)")

    # ============================================================
    # 3. EMPTY & LONG OCR CONTEXT HANDLING
    # ============================================================

    def test_03_empty_and_long_ocr_handling(self):
        print("\nTEST 3: Empty and Long OCR Context Formatting")
        empty_ctx = {
            "application": "TestApp.exe",
            "window_title": "Empty Window",
            "screen_resolution": {"width": 1920, "height": 1080},
            "ocr_text": "",
            "word_count": 0,
            "ocr_lines": []
        }
        empty_fmt = screen_vision.format_context_for_llm(empty_ctx)
        self.assertIn("(No visible text detected on screen)", empty_fmt)

        long_lines = [f"Line {i} text" for i in range(100)]
        long_ctx = {
            "application": "TestApp.exe",
            "window_title": "Long Window",
            "screen_resolution": {"width": 1920, "height": 1080},
            "ocr_text": "\n".join(long_lines),
            "word_count": 200,
            "ocr_lines": long_lines[:40]
        }
        long_fmt = screen_vision.format_context_for_llm(long_ctx)
        self.assertIn("Active Application: TestApp.exe", long_fmt)
        print("-> PASSED (Empty & Long context formatted cleanly)")

    # ============================================================
    # 4. MOCKED AI REASONING WITH SCREEN CONTEXT
    # ============================================================

    @patch("screen_vision.ask_ai_with_screen_context")
    def test_04_ai_reasoning_mock(self, mock_ask):
        print("\nTEST 4: AI Reasoning with Mocked Screen Context")
        mock_ask.return_value = "You are currently using Visual Studio Code."

        res = screen_vision.analyze_screen("what application am I using?")
        self.assertTrue(mock_ask.called)
        self.assertEqual(res, "You are currently using Visual Studio Code.")
        print("-> PASSED (Mocked AI reasoning verified)")

    # ============================================================
    # 5. PURE GRAPHICAL CHART QUERY FALLBACK
    # ============================================================

    def test_05_graphical_query_fallback(self):
        print("\nTEST 5: Pure Graphical Query Fallback Handling")
        # Simulate query asking for pure graphical chart on empty text
        with patch("screen_vision.collect_screen_context") as mock_coll:
            mock_coll.return_value = {
                "application": "Paint",
                "window_title": "Chart",
                "screen_resolution": {"width": 1920, "height": 1080},
                "ocr_text": "",
                "word_count": 0,
                "ocr_lines": []
            }
            resp = screen_vision.analyze_screen("explain this chart")
            self.assertIn("full graphical chart", resp)
            print(f"-> PASSED (Fallback response: '{resp}')")

    # ============================================================
    # 6. VOICE COMMAND ROUTING
    # ============================================================

    def test_06_voice_command_routing(self):
        print("\nTEST 6: Voice Command Routing to Screen Vision")

        resp1 = commands.execute("what application am I using")
        self.assertIsInstance(resp1, str)
        self.assertGreater(len(resp1), 5)

        resp2 = commands.execute("what is on my screen")
        self.assertIsInstance(resp2, str)
        self.assertGreater(len(resp2), 5)

        resp3 = commands.execute("describe my screen")
        self.assertIsInstance(resp3, str)

        print(f"-> PASSED (Command 'what application am I using' response: '{resp1[:90]}...')")

    # ============================================================
    # 7. REGRESSION TESTS FOR SCREEN 1.0 & 1.1 & CORE COMMANDS
    # ============================================================

    def test_07_regression_tests(self):
        print("\nTEST 7: Regression Tests (Screen 1.0, 1.1 & System)")

        # Screen 1.0
        res_resp = commands.execute("what is my screen resolution?")
        self.assertIn("Your screen resolution is", res_resp)

        cap_resp = commands.execute("capture my screen")
        self.assertEqual(cap_resp, "Screen captured.")

        # Screen 1.1 OCR
        ocr_resp = commands.execute("read my screen")
        self.assertIsInstance(ocr_resp, str)

        # Weather & Time
        weather_resp = commands.execute("weather in Visakhapatnam")
        self.assertIn("weather is", weather_resp.lower())

        time_resp = commands.execute("what time is it")
        self.assertIn("The time is", time_resp)

        print("-> PASSED (Screen 1.0, 1.1, and core system commands intact)")


if __name__ == "__main__":
    unittest.main()
