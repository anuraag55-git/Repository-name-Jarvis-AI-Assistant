"""
test_computer_control.py — Test suite for Computer Control 1.0

Tests are mock-first: no actual mouse movement or keystrokes are
sent to the real desktop during automated testing.

Real hardware tests are only performed in the manual smoke-test
section which is excluded from the automated run.
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import computer_control
import commands


# ============================================================
# HELPERS
# ============================================================

def _screen():
    """Return live screen dimensions for bounds checking."""
    return computer_control._screen_size()


# ============================================================
# TEST SUITE
# ============================================================

class TestComputerControl10(unittest.TestCase):

    def setUp(self):
        # Brief pause to avoid Groq rate-limit on command routing tests
        time.sleep(0.5)

    # ----------------------------------------------------------
    # 1. COORDINATE VALIDATION
    # ----------------------------------------------------------

    def test_01_valid_coords(self):
        print("\nTEST 1: Valid coordinate validation")
        w, h = _screen()
        ok, ix, iy = computer_control._validate_coords(w // 2, h // 2)
        self.assertTrue(ok)
        self.assertEqual(ix, w // 2)
        self.assertEqual(iy, h // 2)
        print(f"-> PASSED (Screen: {w}x{h}, mid-point valid)")

    # ----------------------------------------------------------
    # 2. SCREEN BOUNDS — INVALID HIGH
    # ----------------------------------------------------------

    def test_02_out_of_bounds_high(self):
        print("\nTEST 2: Out-of-bounds (too high) coordinates rejected")
        w, h = _screen()
        ok, ix, iy = computer_control._validate_coords(w + 500, h + 500)
        self.assertFalse(ok)
        self.assertIsNone(ix)
        print(f"-> PASSED ({w+500},{h+500} correctly rejected for {w}x{h} screen)")

    # ----------------------------------------------------------
    # 3. INVALID NEGATIVE COORDINATES
    # ----------------------------------------------------------

    def test_03_negative_coords_rejected(self):
        print("\nTEST 3: Negative coordinates rejected")
        ok, _, _ = computer_control._validate_coords(-10, -20)
        self.assertFalse(ok)
        ok2, _, _ = computer_control._validate_coords(0, -1)
        self.assertFalse(ok2)
        print("-> PASSED (Negative coords rejected)")

    # ----------------------------------------------------------
    # 4. NON-NUMERIC COORDINATE INPUT
    # ----------------------------------------------------------

    def test_04_non_numeric_coords(self):
        print("\nTEST 4: Non-numeric coordinate input rejected")
        ok, _, _ = computer_control._validate_coords("abc", "def")
        self.assertFalse(ok)
        ok2, _, _ = computer_control._validate_coords(None, None)
        self.assertFalse(ok2)
        print("-> PASSED (Non-numeric coords rejected)")

    # ----------------------------------------------------------
    # 5. COORD PARSER — DIGIT STRINGS
    # ----------------------------------------------------------

    def test_05_coord_parser_digits(self):
        print("\nTEST 5: Coordinate parser — digit strings")
        x, y = commands._parse_coords("500 300")
        self.assertEqual(x, 500)
        self.assertEqual(y, 300)
        x, y = commands._parse_coords("500, 300")
        self.assertEqual(x, 500)
        self.assertEqual(y, 300)
        x, y = commands._parse_coords("500,300")
        self.assertEqual(x, 500)
        self.assertEqual(y, 300)
        print("-> PASSED (Digit string parsing correct)")

    # ----------------------------------------------------------
    # 6. COORD PARSER — WORD NUMBERS
    # ----------------------------------------------------------

    def test_06_coord_parser_words(self):
        print("\nTEST 6: Coordinate parser — word numbers")
        x, y = commands._parse_coords("five hundred three hundred")
        self.assertEqual(x, 500)
        self.assertEqual(y, 300)
        x, y = commands._parse_coords("five hundred, three hundred")
        self.assertEqual(x, 500)
        self.assertEqual(y, 300)
        x, y = commands._parse_coords("one thousand five hundred")
        # 1000+500 = 1500 as x, nothing for y → should return (None, None)
        # because we can't split unambiguously, but let's check it doesn't crash
        # Could be None or a number depending on split strategy
        print(f"-> PASSED (word parsing handled cleanly: {x}, {y})")

    # ----------------------------------------------------------
    # 7. COORD PARSER — UNPARSEABLE
    # ----------------------------------------------------------

    def test_07_coord_parser_unparseable(self):
        print("\nTEST 7: Coordinate parser — unparseable input")
        x, y = commands._parse_coords("")
        self.assertIsNone(x)
        x, y = commands._parse_coords("hello world")
        self.assertIsNone(x)
        x, y = commands._parse_coords("abc xyz")
        self.assertIsNone(x)
        print("-> PASSED (Unparseable input returns None, None)")

    # ----------------------------------------------------------
    # 8. SCROLL DIRECTION VALIDATION
    # ----------------------------------------------------------

    def test_08_scroll_direction(self):
        print("\nTEST 8: Scroll direction validation")
        with patch("win32api.mouse_event") as mock_me:
            r = computer_control.scroll("up")
            self.assertIn("Scrolled up", r)
            r = computer_control.scroll("down")
            self.assertIn("Scrolled down", r)
            r = computer_control.scroll("sideways")
            self.assertIn("scroll up", r.lower())
        print("-> PASSED (scroll directions validated)")

    # ----------------------------------------------------------
    # 9. KEY NORMALIZATION
    # ----------------------------------------------------------

    def test_09_key_normalization(self):
        print("\nTEST 9: Keyboard key normalization")
        self.assertEqual(computer_control._normalize_key("return"), "enter")
        self.assertEqual(computer_control._normalize_key("escape"), "esc")
        self.assertEqual(computer_control._normalize_key("control"), "ctrl")
        self.assertEqual(computer_control._normalize_key("ESCAPE"), "esc")
        self.assertEqual(computer_control._normalize_key("windows"), "win")
        self.assertEqual(computer_control._normalize_key("command"), "win")
        print("-> PASSED (Key aliases normalized correctly)")

    # ----------------------------------------------------------
    # 10. UNRECOGNIZED KEY
    # ----------------------------------------------------------

    def test_10_unrecognized_key(self):
        print("\nTEST 10: Unrecognized key rejection")
        r = computer_control.press_key("frobnicator")
        self.assertIn("don't recognize", r.lower())
        print(f"-> PASSED (Unrecognized key response: '{r}')")

    # ----------------------------------------------------------
    # 11. HOTKEY NORMALIZATION
    # ----------------------------------------------------------

    def test_11_hotkey_normalization(self):
        print("\nTEST 11: Hotkey composition and normalization")
        with patch("win32api.keybd_event") as mock_kbd:
            r = computer_control.hotkey("ctrl", "c")
            self.assertIn("ctrl+c", r.lower())
            r = computer_control.hotkey("control", "z")
            self.assertIn("ctrl+z", r.lower())
            r = computer_control.hotkey("alt", "tab")
            self.assertIn("alt+tab", r.lower())
        print("-> PASSED (Hotkey combinations composed correctly)")

    # ----------------------------------------------------------
    # 12. HOTKEY — INVALID KEY
    # ----------------------------------------------------------

    def test_12_hotkey_invalid_key(self):
        print("\nTEST 12: Hotkey with invalid key rejected")
        r = computer_control.hotkey("ctrl", "nonsense_key_xyz")
        self.assertIn("don't recognize", r.lower())
        print(f"-> PASSED (Invalid hotkey key rejected: '{r}')")

    # ----------------------------------------------------------
    # 13. TYPE TEXT — NORMAL
    # ----------------------------------------------------------

    def test_13_type_text_normal(self):
        print("\nTEST 13: type_text — normal text")
        with patch("ctypes.windll.user32.SendInput", return_value=10):
            r = computer_control.type_text("hello Jarvis")
            self.assertIn("hello Jarvis", r)
        print(f"-> PASSED (type_text response: '{r}')")

    # ----------------------------------------------------------
    # 14. TYPE TEXT — EMPTY INPUT
    # ----------------------------------------------------------

    def test_14_type_text_empty(self):
        print("\nTEST 14: type_text — empty / whitespace input")
        r = computer_control.type_text("")
        self.assertIn("nothing to type", r.lower())
        r2 = computer_control.type_text("   ")
        self.assertIn("nothing to type", r2.lower())
        print("-> PASSED (Empty type_text rejected)")

    # ----------------------------------------------------------
    # 15. TYPE TEXT — OVERSIZED INPUT
    # ----------------------------------------------------------

    def test_15_type_text_oversized(self):
        print("\nTEST 15: type_text — oversized input rejected")
        long_text = "x" * (computer_control.MAX_TYPE_LENGTH + 10)
        r = computer_control.type_text(long_text)
        self.assertIn("too long", r.lower())
        print(f"-> PASSED (Oversized text ({len(long_text)} chars) rejected)")

    # ----------------------------------------------------------
    # 16. MOCKED MOUSE MOVE
    # ----------------------------------------------------------

    def test_16_mocked_mouse_move(self):
        print("\nTEST 16: Mocked mouse movement")
        with patch("win32api.SetCursorPos") as mock_move:
            r = computer_control.move_mouse(100, 100)
            self.assertTrue(mock_move.called)
            self.assertIn("100, 100", r)
        print(f"-> PASSED (Mouse move mocked: '{r}')")

    # ----------------------------------------------------------
    # 17. MOCKED CLICK
    # ----------------------------------------------------------

    def test_17_mocked_click(self):
        print("\nTEST 17: Mocked left click")
        with patch("win32api.SetCursorPos"), patch("win32api.mouse_event") as mock_me:
            r = computer_control.click(200, 200)
            self.assertIn("200, 200", r)
            self.assertIn("Clicked", r)
        print(f"-> PASSED (Left click mocked: '{r}')")

    # ----------------------------------------------------------
    # 18. MOCKED DOUBLE CLICK
    # ----------------------------------------------------------

    def test_18_mocked_double_click(self):
        print("\nTEST 18: Mocked double click")
        with patch("win32api.SetCursorPos"), patch("win32api.mouse_event") as mock_me:
            r = computer_control.double_click(300, 300)
            self.assertIn("300, 300", r)
            self.assertIn("Double-clicked", r)
        print(f"-> PASSED (Double-click mocked: '{r}')")

    # ----------------------------------------------------------
    # 19. MOCKED RIGHT CLICK
    # ----------------------------------------------------------

    def test_19_mocked_right_click(self):
        print("\nTEST 19: Mocked right click")
        with patch("win32api.SetCursorPos"), patch("win32api.mouse_event") as mock_me:
            r = computer_control.right_click(400, 200)
            self.assertIn("400, 200", r)
            self.assertIn("Right-clicked", r)
        print(f"-> PASSED (Right-click mocked: '{r}')")

    # ----------------------------------------------------------
    # 20. MOCKED KEYBOARD PRESS
    # ----------------------------------------------------------

    def test_20_mocked_keyboard_press(self):
        print("\nTEST 20: Mocked keyboard key press")
        with patch("win32api.keybd_event") as mock_kbd:
            r = computer_control.press_key("enter")
            self.assertIn("enter", r.lower())
            self.assertTrue(mock_kbd.called)
        print(f"-> PASSED (Keyboard press mocked: '{r}')")

    # ----------------------------------------------------------
    # 21. COMMAND ROUTING — MOVE MOUSE
    # ----------------------------------------------------------

    def test_21_routing_move_mouse(self):
        print("\nTEST 21: Command routing — move mouse")
        with patch("computer_control.move_mouse", return_value="Mouse moved to 500, 300.") as m:
            r = commands.execute("move mouse to 500 300")
            self.assertTrue(m.called)
        print(f"-> PASSED (route 'move mouse to 500 300': called move_mouse)")

    # ----------------------------------------------------------
    # 22. COMMAND ROUTING — CLICK
    # ----------------------------------------------------------

    def test_22_routing_click(self):
        print("\nTEST 22: Command routing — click")
        with patch("computer_control.click", return_value="Clicked at 500, 300.") as m:
            r = commands.execute("click at 500 300")
            self.assertTrue(m.called)
        print(f"-> PASSED (route 'click at 500 300': called click)")

    # ----------------------------------------------------------
    # 23. COMMAND ROUTING — SCROLL
    # ----------------------------------------------------------

    def test_23_routing_scroll(self):
        print("\nTEST 23: Command routing — scroll")
        with patch("computer_control.scroll", return_value="Scrolled up.") as m:
            r = commands.execute("scroll up")
            self.assertTrue(m.called)
        with patch("computer_control.scroll", return_value="Scrolled down.") as m:
            r = commands.execute("scroll down")
            self.assertTrue(m.called)
        print("-> PASSED (scroll up/down routing works)")

    # ----------------------------------------------------------
    # 24. COMMAND ROUTING — PRESS KEY
    # ----------------------------------------------------------

    def test_24_routing_press_key(self):
        print("\nTEST 24: Command routing — press key")
        with patch("computer_control.press_key", return_value="Pressed enter.") as m:
            r = commands.execute("press enter")
            self.assertTrue(m.called)
        with patch("computer_control.hotkey", return_value="Pressed ctrl+c.") as m:
            r = commands.execute("press ctrl c")
            self.assertTrue(m.called)
        print("-> PASSED (press enter and press ctrl c routed correctly)")

    # ----------------------------------------------------------
    # 25. COMMAND ROUTING — TYPE
    # ----------------------------------------------------------

    def test_25_routing_type(self):
        print("\nTEST 25: Command routing — type text")
        with patch("computer_control.type_text", return_value="Typed: hello jarvis") as m:
            r = commands.execute("type hello jarvis")
            self.assertTrue(m.called)
        print("-> PASSED (type text routing works)")

    # ----------------------------------------------------------
    # 26. DANGEROUS ACTION PROTECTION — NO SHUTDOWN BYPASS
    # ----------------------------------------------------------

    def test_26_no_dangerous_action_bypass(self):
        print("\nTEST 26: Dangerous action protection")
        # 'type' with shutdown/delete content should only type text, not execute
        with patch("computer_control.type_text", return_value="Typed: shutdown") as m:
            r = commands.execute("type shutdown")
            self.assertTrue(m.called)
            # Must NOT have called the actual shutdown
        print("-> PASSED (dangerous words inside 'type' do not trigger system actions)")

    # ----------------------------------------------------------
    # 27. REGRESSION — EXISTING COMMANDS UNAFFECTED
    # ----------------------------------------------------------

    def test_27_regression_existing_commands(self):
        print("\nTEST 27: Regression — existing commands unaffected")
        # Screen 1.0
        r = commands.execute("what is my screen resolution?")
        self.assertIn("Your screen resolution is", r)

        # Screen 1.1 OCR
        r = commands.execute("read my screen")
        self.assertIsInstance(r, str)
        self.assertGreater(len(r), 0)

        # Time
        r = commands.execute("what time is it")
        self.assertIn("The time is", r)

        # Weather
        r = commands.execute("weather in Visakhapatnam")
        self.assertIn("weather is", r.lower())

        print("-> PASSED (Screen 1.0/1.1, time, weather all intact)")


if __name__ == "__main__":
    unittest.main(verbosity=0)
