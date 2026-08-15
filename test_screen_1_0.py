import sys
import os
import time
import unittest
from PIL import Image

import screen_control
import commands


class TestScreenRecognition10(unittest.TestCase):

    def setUp(self):
        time.sleep(1.0)

    # ============================================================
    # DIRECT SCREEN CONTROL MODULE TESTS
    # ============================================================

    def test_01_get_screen_size(self):
        print("\nTEST 1: Get Screen Size")
        w, h = screen_control.get_screen_size()
        self.assertGreater(w, 0)
        self.assertGreater(h, 0)
        print(f"-> PASSED (Resolution: {w}x{h})")

    def test_02_capture_screen(self):
        print("\nTEST 2: Full Screen Capture (In-Memory)")
        initial_files = os.listdir(os.path.join("data", "screenshots")) if os.path.exists(os.path.join("data", "screenshots")) else []
        img = screen_control.capture_screen()
        self.assertIsNotNone(img)
        self.assertIsInstance(img, Image.Image)
        self.assertGreater(img.width, 0)
        self.assertGreater(img.height, 0)
        
        # Verify no permanent file created by capture_screen
        current_files = os.listdir(os.path.join("data", "screenshots")) if os.path.exists(os.path.join("data", "screenshots")) else []
        self.assertEqual(len(initial_files), len(current_files))
        print("-> PASSED (Captured in-memory without saving file)")

    def test_03_capture_active_window(self):
        print("\nTEST 3: Active Window Capture (In-Memory)")
        img, title = screen_control.capture_active_window()
        self.assertIsNotNone(img)
        self.assertIsInstance(img, Image.Image)
        self.assertIsInstance(title, str)
        print(f"-> PASSED (Captured window '{title}': {img.width}x{img.height})")

    def test_04_save_screenshot(self):
        print("\nTEST 4: Save Screenshot (Explicit Save)")
        res = screen_control.save_screenshot()
        self.assertEqual(res, "Screenshot saved.")
        
        # Verify file creation & validity
        screenshots_dir = os.path.join("data", "screenshots")
        files = [f for f in os.listdir(screenshots_dir) if f.startswith("screenshot_") and f.endswith(".png")]
        self.assertGreater(len(files), 0)
        latest_file = os.path.join(screenshots_dir, sorted(files)[-1])
        
        # Open saved image to verify validity
        saved_img = Image.open(latest_file)
        self.assertGreater(saved_img.width, 0)
        saved_img.close()
        print(f"-> PASSED (Saved image verified: {latest_file})")

    # ============================================================
    # VOICE COMMAND ROUTING TESTS
    # ============================================================

    def test_05_screen_resolution_command(self):
        print("\nTEST 5: Voice Command 'what is my screen resolution?'")
        resp = commands.execute("what is my screen resolution?")
        self.assertIn("Your screen resolution is", resp)
        print(f"-> PASSED (Response: '{resp}')")

    def test_06_take_screenshot_command(self):
        print("\nTEST 6: Voice Command 'take a screenshot'")
        resp = commands.execute("take a screenshot")
        self.assertEqual(resp, "Screenshot saved.")
        print(f"-> PASSED (Response: '{resp}')")

    def test_07_capture_screen_command(self):
        print("\nTEST 7: Voice Command 'capture my screen'")
        resp = commands.execute("capture my screen")
        self.assertEqual(resp, "Screen captured.")
        print(f"-> PASSED (Response: '{resp}')")

    def test_08_capture_active_window_command(self):
        print("\nTEST 8: Voice Command 'capture the active window'")
        resp = commands.execute("capture the active window")
        self.assertTrue(resp.startswith("Captured ") or resp == "Screen captured.")
        print(f"-> PASSED (Response: '{resp}')")

    # ============================================================
    # REGRESSION TESTS FOR EXISTING COMMANDS
    # ============================================================

    def test_09_weather_regression(self):
        print("\nTEST 9: Regression - Weather")
        resp = commands.execute("weather in Visakhapatnam")
        self.assertIn("weather is", resp.lower())
        print("-> PASSED")

    def test_10_time_date_timer_regression(self):
        print("\nTEST 10: Regression - Time & Date & Timer")
        time_resp = commands.execute("what time is it")
        date_resp = commands.execute("what is today's date")
        timer_resp = commands.execute("set a timer for 10 seconds")
        self.assertIn("The time is", time_resp)
        self.assertIn("Today is", date_resp)
        self.assertIn("Timer set for 10 seconds", timer_resp)
        print("-> PASSED")

    def test_11_system_info_regression(self):
        print("\nTEST 11: Regression - System Information")
        bat_resp = commands.execute("battery level")
        cpu_resp = commands.execute("cpu usage")
        self.assertIsInstance(bat_resp, str)
        self.assertIn("cpu usage", cpu_resp.lower())
        print("-> PASSED")


if __name__ == "__main__":
    unittest.main()
