import sys
import os
import time
import unittest
from PIL import Image, ImageDraw

import screen_ocr
import screen_control
import commands


class TestScreenOCR11(unittest.TestCase):

    def setUp(self):
        time.sleep(1.0)

    # ============================================================
    # 1. WINOCR IMPORT / INITIALIZATION
    # ============================================================

    def test_01_winocr_initialization(self):
        print("\nTEST 1: winocr Import & Initialization")
        self.assertIsNotNone(screen_ocr.winocr)
        print("-> PASSED (winocr initialized successfully)")

    # ============================================================
    # 2. OCR ON CONTROLLED TEST IMAGE (IN-MEMORY)
    # ============================================================

    def test_02_controlled_test_image_ocr(self):
        print("\nTEST 2: Controlled Test Image OCR (In-Memory)")
        img = Image.new("RGB", (600, 150), color=(255, 255, 255))
        d = ImageDraw.Draw(img)
        d.text((40, 50), "Hello Jarvis OCR Testing 123", fill=(0, 0, 0))

        text = screen_ocr.extract_text(img)
        self.assertIsInstance(text, str)
        self.assertIn("Jarvis", text)
        print(f"-> PASSED (Extracted text: '{text}')")

    # ============================================================
    # 3. OCR ON CURRENT SCREEN
    # ============================================================

    def test_03_current_screen_ocr(self):
        print("\nTEST 3: Current Screen OCR")
        text = screen_ocr.extract_text_from_screen()
        self.assertIsInstance(text, str)
        self.assertGreater(len(text), 0)
        print(f"-> PASSED (Extracted {len(text)} characters from live screen)")

    # ============================================================
    # 4. OCR ON ACTIVE WINDOW
    # ============================================================

    def test_04_active_window_ocr(self):
        print("\nTEST 4: Active Window OCR")
        text, title = screen_ocr.extract_text_from_active_window()
        self.assertIsInstance(text, str)
        self.assertIsInstance(title, str)
        print(f"-> PASSED (Extracted {len(text)} characters from window '{title}')")

    # ============================================================
    # 5. EMPTY / NO-TEXT SCREEN HANDLING
    # ============================================================

    def test_05_empty_screen_handling(self):
        print("\nTEST 5: Empty / Blank Image OCR Handling")
        blank_img = Image.new("RGB", (300, 100), color=(255, 255, 255))
        text = screen_ocr.extract_text(blank_img)
        self.assertEqual(text, "")

        summary = screen_ocr.summarize_ocr_text("", window_title="Test Window")
        self.assertIn("couldn't read any text", summary)
        print(f"-> PASSED (Summary response: '{summary}')")

    # ============================================================
    # 6. ERROR HANDLING
    # ============================================================

    def test_06_error_handling(self):
        print("\nTEST 6: Error Handling")
        # None image fallback
        data = screen_ocr.extract_ocr_data(image=None)
        self.assertIsInstance(data, dict)
        self.assertIn("text", data)
        self.assertIn("lines", data)
        print("-> PASSED (Handled None image & fallback cleanly)")

    # ============================================================
    # 7. STRUCTURED OCR DATA
    # ============================================================

    def test_07_structured_ocr_data(self):
        print("\nTEST 7: Structured OCR Data Parsing")
        img = Image.new("RGB", (500, 100), color=(255, 255, 255))
        d = ImageDraw.Draw(img)
        d.text((30, 30), "Python 3.13 OCR Test", fill=(0, 0, 0))

        data = screen_ocr.extract_ocr_data(img)
        self.assertIsInstance(data, dict)
        self.assertIn("text", data)
        self.assertIn("word_count", data)
        self.assertIn("lines", data)
        self.assertGreater(data["word_count"], 0)
        self.assertGreater(len(data["lines"]), 0)

        # Check line & word bounding rect structures
        first_line = data["lines"][0]
        self.assertIn("text", first_line)
        self.assertIn("words", first_line)
        print(f"-> PASSED (Structured words: {data['word_count']}, lines: {len(data['lines'])})")

    # ============================================================
    # 8. VOICE COMMAND ROUTING
    # ============================================================

    def test_08_voice_command_routing(self):
        print("\nTEST 8: Voice Command Routing")

        resp1 = commands.execute("read my screen")
        self.assertIsInstance(resp1, str)
        self.assertGreater(len(resp1), 5)

        resp2 = commands.execute("read the text on my screen")
        self.assertIsInstance(resp2, str)

        resp3 = commands.execute("read the active window")
        self.assertIsInstance(resp3, str)

        resp4 = commands.execute("what does this error say")
        self.assertIsInstance(resp4, str)

        print(f"-> PASSED (Command 'read my screen' response: '{resp1[:90]}...')")

    # ============================================================
    # 9. LONG-TEXT HANDLING & ERROR PRIORITIZATION
    # ============================================================

    def test_09_long_text_and_error_handling(self):
        print("\nTEST 9: Long-Text & Error Prioritization Summarization")

        # Long text simulation
        long_text = "\n".join([f"Line {i} containing some sample text words for testing." for i in range(50)])
        summary = screen_ocr.summarize_ocr_text(long_text)
        self.assertIn("contains about", summary)
        self.assertIn("Top visible text:", summary)

        # Error prioritization simulation
        error_text = "Status OK\nSystem normal\nCritical Error: Database connection failed in module main.py\nProcess ended."
        err_summary = screen_ocr.summarize_ocr_text(error_text, error_mode=True)
        self.assertIn("The screen shows an error:", err_summary)
        self.assertIn("Database connection failed", err_summary)

        print("-> PASSED (Long text summarized & error line prioritized)")

    # ============================================================
    # 10. REGRESSION TESTS
    # ============================================================

    def test_10_regression_tests(self):
        print("\nTEST 10: Regression Tests for Screen 1.0 & System Commands")

        # Screen 1.0 resolution & screenshot
        res_resp = commands.execute("what is my screen resolution?")
        self.assertIn("Your screen resolution is", res_resp)

        cap_resp = commands.execute("capture my screen")
        self.assertEqual(cap_resp, "Screen captured.")

        # System & Weather
        weather_resp = commands.execute("weather in Visakhapatnam")
        self.assertIn("weather is", weather_resp.lower())

        time_resp = commands.execute("what time is it")
        self.assertIn("The time is", time_resp)

        print("-> PASSED (Screen 1.0 and core commands intact)")


if __name__ == "__main__":
    unittest.main()
