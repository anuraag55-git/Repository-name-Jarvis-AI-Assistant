"""
computer_control.py — Computer Control 1.0 for Jarvis

Provides user-directed computer input actions:
    - Mouse movement
    - Left / double / right click
    - Scrolling
    - Keyboard key presses
    - Hotkeys (multi-key shortcuts)
    - Text typing (Unicode via SendInput)

SAFETY RULES:
    - All actions are USER-DIRECTED ONLY.
    - No autonomous clicking, typing, or browsing.
    - No dangerous system operations (shutdown/delete/etc.).
    - Invalid coordinates are rejected — never guessed.
    - Coordinates are validated against live screen dimensions.

DEPENDENCY:
    - pywin32 (win32api, win32con) — already installed.
    - ctypes (stdlib) — for SendInput Unicode typing.
"""

import time
import ctypes
import ctypes.wintypes

import win32api
import win32con

# ============================================================
# CONSTANTS & KEYBOARD MAP
# ============================================================

# Max text length for type_text
MAX_TYPE_LENGTH = 500

# Scroll amount per command (Windows WHEEL_DELTA units; 120 = 1 notch)
SCROLL_AMOUNT = 3 * 120

# Inter-event delay (seconds) for reliable input on fast systems
EVENT_DELAY = 0.04

# Virtual key code table
_VK_MAP = {
    "enter":    win32con.VK_RETURN,
    "return":   win32con.VK_RETURN,
    "escape":   win32con.VK_ESCAPE,
    "esc":      win32con.VK_ESCAPE,
    "tab":      win32con.VK_TAB,
    "space":    win32con.VK_SPACE,
    "backspace": win32con.VK_BACK,
    "delete":   win32con.VK_DELETE,
    "insert":   win32con.VK_INSERT,
    "home":     win32con.VK_HOME,
    "end":      win32con.VK_END,
    "pageup":   win32con.VK_PRIOR,
    "page_up":  win32con.VK_PRIOR,
    "pagedown": win32con.VK_NEXT,
    "page_down": win32con.VK_NEXT,
    "up":       win32con.VK_UP,
    "down":     win32con.VK_DOWN,
    "left":     win32con.VK_LEFT,
    "right":    win32con.VK_RIGHT,
    "ctrl":     win32con.VK_CONTROL,
    "control":  win32con.VK_CONTROL,
    "alt":      win32con.VK_MENU,
    "shift":    win32con.VK_SHIFT,
    "win":      win32con.VK_LWIN,
    "windows":  win32con.VK_LWIN,
    "command":  win32con.VK_LWIN,
    "super":    win32con.VK_LWIN,
    "print":    win32con.VK_SNAPSHOT,
    "screenshot": win32con.VK_SNAPSHOT,
}

# Add single letters a-z → VkKeyScan
for _c in "abcdefghijklmnopqrstuvwxyz":
    _VK_MAP[_c] = win32api.VkKeyScan(_c) & 0xFF

# Add digits 0-9
for _d in "0123456789":
    _VK_MAP[_d] = win32api.VkKeyScan(_d) & 0xFF

# Add F1-F12
for _i in range(1, 13):
    _VK_MAP[f"f{_i}"] = win32con.VK_F1 + (_i - 1)


# ============================================================
# SENDINPUT STRUCTURES (for Unicode text typing)
# ============================================================

INPUT_KEYBOARD = 1
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP  = 0x0002


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk",         ctypes.c_ushort),
        ("wScan",       ctypes.c_ushort),
        ("dwFlags",     ctypes.c_ulong),
        ("time",        ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", _KEYBDINPUT)]


class _INPUT(ctypes.Structure):
    _fields_ = [
        ("type",   ctypes.c_ulong),
        ("_input", _INPUT_UNION),
    ]


def _make_unicode_inputs(char):
    """Return a (keydown, keyup) pair of _INPUT structs for a Unicode character."""
    code = ord(char)
    result = []
    for flag in (0, KEYEVENTF_KEYUP):
        ki = _KEYBDINPUT(
            wVk=0,
            wScan=code,
            dwFlags=KEYEVENTF_UNICODE | flag,
            time=0,
            dwExtraInfo=ctypes.pointer(ctypes.c_ulong(0)),
        )
        result.append(_INPUT(type=INPUT_KEYBOARD, _input=_INPUT_UNION(ki=ki)))
    return result


# ============================================================
# SCREEN BOUNDS HELPER
# ============================================================

def _screen_size():
    """Return (width, height) of the primary display from Windows API."""
    w = ctypes.windll.user32.GetSystemMetrics(0)
    h = ctypes.windll.user32.GetSystemMetrics(1)
    return w, h


def _validate_coords(x, y):
    """
    Validate that (x, y) are integers within screen bounds.
    Returns (True, int_x, int_y) or (False, None, None).
    """
    try:
        ix, iy = int(x), int(y)
    except (TypeError, ValueError):
        return False, None, None

    width, height = _screen_size()
    if ix < 0 or iy < 0 or ix >= width or iy >= height:
        return False, None, None

    return True, ix, iy


# ============================================================
# MOUSE: MOVE
# ============================================================

def move_mouse(x, y):
    """
    Move the mouse cursor to (x, y) without clicking.

    Args:
        x: Horizontal coordinate (integer or numeric string).
        y: Vertical coordinate (integer or numeric string).

    Returns:
        str: Voice-friendly result message.
    """
    valid, ix, iy = _validate_coords(x, y)
    if not valid:
        width, height = _screen_size()
        print(f"[ComputerControl] Invalid move coords: ({x}, {y}). Screen: {width}x{height}")
        return f"I couldn't move the mouse. Coordinates must be within the screen bounds of {width} by {height}."

    try:
        win32api.SetCursorPos((ix, iy))
        print(f"[ComputerControl] Mouse moved to ({ix}, {iy})")
        return f"Mouse moved to {ix}, {iy}."
    except Exception as e:
        print(f"[ComputerControl] Move error: {e}")
        return "Mouse movement failed."


# ============================================================
# MOUSE: LEFT CLICK
# ============================================================

def click(x, y):
    """
    Move to (x, y) and perform a single left click.

    Returns:
        str: Voice-friendly result message.
    """
    valid, ix, iy = _validate_coords(x, y)
    if not valid:
        width, height = _screen_size()
        print(f"[ComputerControl] Invalid click coords: ({x}, {y}). Screen: {width}x{height}")
        return f"I couldn't click. Coordinates must be within the screen bounds of {width} by {height}."

    try:
        win32api.SetCursorPos((ix, iy))
        time.sleep(EVENT_DELAY)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(EVENT_DELAY)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        print(f"[ComputerControl] Left click at ({ix}, {iy})")
        return f"Clicked at {ix}, {iy}."
    except Exception as e:
        print(f"[ComputerControl] Click error: {e}")
        return "Click action failed."


# ============================================================
# MOUSE: DOUBLE CLICK
# ============================================================

def double_click(x, y):
    """
    Move to (x, y) and perform a double left click.

    Returns:
        str: Voice-friendly result message.
    """
    valid, ix, iy = _validate_coords(x, y)
    if not valid:
        width, height = _screen_size()
        print(f"[ComputerControl] Invalid double-click coords: ({x}, {y}). Screen: {width}x{height}")
        return f"I couldn't double-click. Coordinates must be within the screen bounds of {width} by {height}."

    try:
        win32api.SetCursorPos((ix, iy))
        time.sleep(EVENT_DELAY)
        for _ in range(2):
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(EVENT_DELAY)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(EVENT_DELAY)
        print(f"[ComputerControl] Double-click at ({ix}, {iy})")
        return f"Double-clicked at {ix}, {iy}."
    except Exception as e:
        print(f"[ComputerControl] Double-click error: {e}")
        return "Double-click action failed."


# ============================================================
# MOUSE: RIGHT CLICK
# ============================================================

def right_click(x, y):
    """
    Move to (x, y) and perform a single right click.

    Returns:
        str: Voice-friendly result message.
    """
    valid, ix, iy = _validate_coords(x, y)
    if not valid:
        width, height = _screen_size()
        print(f"[ComputerControl] Invalid right-click coords: ({x}, {y}). Screen: {width}x{height}")
        return f"I couldn't right-click. Coordinates must be within the screen bounds of {width} by {height}."

    try:
        win32api.SetCursorPos((ix, iy))
        time.sleep(EVENT_DELAY)
        win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
        time.sleep(EVENT_DELAY)
        win32api.mouse_event(win32con.MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
        print(f"[ComputerControl] Right-click at ({ix}, {iy})")
        return f"Right-clicked at {ix}, {iy}."
    except Exception as e:
        print(f"[ComputerControl] Right-click error: {e}")
        return "Right-click action failed."


# ============================================================
# MOUSE: SCROLL
# ============================================================

def scroll(direction="down", amount=None):
    """
    Scroll the mouse wheel at the current cursor position.

    Args:
        direction: "up" or "down" (case-insensitive).
        amount:    Optional override for scroll units (default: SCROLL_AMOUNT).

    Returns:
        str: Voice-friendly result message.
    """
    direction = str(direction).strip().lower()

    if direction not in ("up", "down"):
        print(f"[ComputerControl] Invalid scroll direction: {direction}")
        return "Please say 'scroll up' or 'scroll down'."

    # Positive = scroll up, negative = scroll down (Windows convention)
    delta = SCROLL_AMOUNT if direction == "up" else -SCROLL_AMOUNT

    if amount is not None:
        try:
            custom = int(amount)
            if 1 <= custom <= 20:
                delta = custom * 120 * (1 if direction == "up" else -1)
        except (TypeError, ValueError):
            pass  # Ignore and use default

    try:
        win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, delta, 0)
        print(f"[ComputerControl] Scroll {direction} (delta={delta})")
        return f"Scrolled {direction}."
    except Exception as e:
        print(f"[ComputerControl] Scroll error: {e}")
        return "Scroll action failed."


# ============================================================
# KEYBOARD: NORMALIZE KEY NAME
# ============================================================

def _normalize_key(key):
    """
    Normalize a key name string to a canonical lowercase form.
    Returns the entry in _VK_MAP or None if unrecognized.
    """
    k = str(key).strip().lower()
    # Handle aliases
    aliases = {
        "control": "ctrl",
        "return":  "enter",
        "escape":  "esc",
        "windows": "win",
        "command": "win",
        "super":   "win",
        "del":     "delete",
        "ins":     "insert",
        "pgup":    "pageup",
        "pgdn":    "pagedown",
        "pg_up":   "pageup",
        "pg_dn":   "pagedown",
        "pg up":   "pageup",
        "pg down": "pagedown",
    }
    k = aliases.get(k, k)
    return k


def _vk_for_key(key):
    """
    Return the Windows Virtual Key code for a key name string.
    Returns None if unrecognized.
    """
    k = _normalize_key(key)
    return _VK_MAP.get(k)


# ============================================================
# KEYBOARD: PRESS KEY
# ============================================================

def press_key(key):
    """
    Press and release a single keyboard key.

    Args:
        key: Key name string (e.g. "enter", "escape", "f5", "a").

    Returns:
        str: Voice-friendly result message.
    """
    vk = _vk_for_key(key)
    if vk is None:
        print(f"[ComputerControl] Unrecognized key: '{key}'")
        return f"I don't recognize the key '{key}'."

    try:
        win32api.keybd_event(vk, 0, 0, 0)
        time.sleep(EVENT_DELAY)
        win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)
        canonical = _normalize_key(key)
        print(f"[ComputerControl] Key press: {canonical} (VK={vk})")
        return f"Pressed {canonical}."
    except Exception as e:
        print(f"[ComputerControl] Key press error: {e}")
        return f"Failed to press '{key}'."


# ============================================================
# KEYBOARD: HOTKEY
# ============================================================

def hotkey(*keys):
    """
    Press a combination of keys simultaneously (e.g. Ctrl+C).

    Args:
        *keys: Sequence of key name strings.

    Returns:
        str: Voice-friendly result message.
    """
    if not keys:
        return "No keys specified for hotkey."

    # Resolve all VK codes first — reject if any key is unrecognized
    vk_codes = []
    for k in keys:
        vk = _vk_for_key(k)
        if vk is None:
            print(f"[ComputerControl] Hotkey: unrecognized key '{k}'")
            return f"I don't recognize the key '{k}' in that shortcut."
        vk_codes.append(vk)

    try:
        # Press all keys down in order
        for vk in vk_codes:
            win32api.keybd_event(vk, 0, 0, 0)
            time.sleep(EVENT_DELAY)

        # Release all keys in reverse order
        for vk in reversed(vk_codes):
            win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(EVENT_DELAY)

        combo = "+".join(_normalize_key(k) for k in keys)
        print(f"[ComputerControl] Hotkey: {combo}")
        return f"Pressed {combo}."
    except Exception as e:
        print(f"[ComputerControl] Hotkey error: {e}")
        return "Hotkey action failed."


# ============================================================
# KEYBOARD: TYPE TEXT (Unicode via SendInput)
# ============================================================

def type_text(text):
    """
    Type a string of text using Unicode SendInput.
    Preserves spaces and punctuation exactly.
    Does NOT press Enter automatically.

    Args:
        text: The exact string to type.

    Returns:
        str: Voice-friendly result message.
    """
    if not text or not text.strip():
        return "There is nothing to type."

    if len(text) > MAX_TYPE_LENGTH:
        print(f"[ComputerControl] type_text: text too long ({len(text)} chars)")
        return f"The text is too long to type. Maximum is {MAX_TYPE_LENGTH} characters."

    try:
        all_inputs = []
        for char in text:
            all_inputs.extend(_make_unicode_inputs(char))

        arr = (_INPUT * len(all_inputs))(*all_inputs)
        sent = ctypes.windll.user32.SendInput(len(all_inputs), arr, ctypes.sizeof(_INPUT))
        print(f"[ComputerControl] Typed {sent // 2} characters: '{text[:40]}{'...' if len(text) > 40 else ''}'")
        return f"Typed: {text[:60]}{'...' if len(text) > 60 else ''}"
    except Exception as e:
        print(f"[ComputerControl] type_text error: {e}")
        return "Text typing failed."


# ============================================================
# COMPUTER CONTROL 2.0 — OCR TARGET IDENTIFICATION
# ============================================================

MIN_TARGET_CONFIDENCE = 0.75


def _rect_center(rect):
    """Return (x, y) center from a winocr bounding_rect dict."""
    if not rect:
        return None
    try:
        x = int(rect.get("x", 0))
        y = int(rect.get("y", 0))
        w = int(rect.get("width", 0))
        h = int(rect.get("height", 0))
        if w <= 0 or h <= 0:
            return None
        return x + w // 2, y + h // 2
    except (TypeError, ValueError):
        return None


def find_text_target(label, ocr_data=None, min_confidence=MIN_TARGET_CONFIDENCE):
    """
    Locate on-screen text matching *label* using OCR word bounding boxes.

    Returns dict with keys: x, y, confidence, matched_text — or None.
    Never guesses coordinates when confidence is below threshold.
    """
    import screen_ocr

    label = (label or "").strip().lower()
    if not label:
        return None

    if ocr_data is None:
        ocr_data = screen_ocr.extract_ocr_data()

    if ocr_data.get("error"):
        return None

    candidates = []
    label_words = label.split()

    for line in ocr_data.get("lines", []):
        words = line.get("words", [])
        if not words:
            continue

        # Single-word and multi-word phrase matching
        for i in range(len(words)):
            for length in range(1, min(len(label_words) + 2, len(words) - i + 1)):
                chunk = words[i:i + length]
                chunk_text = " ".join(
                    w.get("text", "").strip().lower() for w in chunk
                ).strip()
                if not chunk_text:
                    continue

                if chunk_text == label or label in chunk_text or chunk_text in label:
                    rects = [w.get("bounding_rect", {}) for w in chunk]
                    xs, ys = [], []
                    for r in rects:
                        c = _rect_center(r)
                        if c:
                            xs.append(c[0])
                            ys.append(c[1])
                    if not xs:
                        continue

                    # Score: exact match > partial; longer match > shorter
                    score = 0.5
                    if chunk_text == label:
                        score = 1.0
                    elif label in chunk_text:
                        score = 0.85
                    elif chunk_text in label:
                        score = 0.8

                    candidates.append({
                        "x": sum(xs) // len(xs),
                        "y": sum(ys) // len(ys),
                        "confidence": score,
                        "matched_text": chunk_text,
                    })

    if not candidates:
        return None

    best = max(candidates, key=lambda c: c["confidence"])
    if best["confidence"] < min_confidence:
        return None

    return best


def click_text_target(label, min_confidence=MIN_TARGET_CONFIDENCE):
    """
    Safe target-based click pipeline:
    OBSERVE (OCR) → IDENTIFY → CONFIDENCE CHECK → CLICK

    Returns a voice-friendly message. Never clicks uncertain targets.
    """
    target = find_text_target(label, min_confidence=min_confidence)

    if target is None:
        return (
            f"I couldn't confidently locate '{label}' on screen. "
            "Please try again or provide coordinates."
        )

    x, y = target["x"], target["y"]
    matched = target["matched_text"]
    print(
        f"[ComputerControl 2.0] Target '{label}' matched '{matched}' "
        f"at ({x}, {y}) confidence={target['confidence']:.2f}"
    )
    return click(x, y)
