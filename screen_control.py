import os
from datetime import datetime
from PIL import ImageGrab

try:
    import win32gui
except ImportError:
    win32gui = None


# ============================================================
# GET SCREEN SIZE
# ============================================================

def get_screen_size():
    """
    Return current primary screen resolution as (width, height).
    """
    try:
        img = ImageGrab.grab()
        return img.size
    except Exception as e:
        print("Screen Size Error:", e)
        return (0, 0)


# ============================================================
# CAPTURE SCREEN
# ============================================================

def capture_screen(bbox=None):
    """
    Capture full screen or specified bounding box (left, top, right, bottom).
    Returns PIL Image or None on error.
    Does NOT permanently save the screenshot.
    """
    try:
        if bbox:
            img = ImageGrab.grab(bbox=bbox)
        else:
            img = ImageGrab.grab()
        return img
    except Exception as e:
        print("Screen Capture Error:", e)
        return None


# ============================================================
# CAPTURE ACTIVE WINDOW
# ============================================================

def capture_active_window():
    """
    Capture current foreground window using win32gui.
    Falls back gracefully to full screen capture if unavailable or minimized.
    Returns (PIL Image, window_title) tuple.
    """
    if win32gui is not None:
        try:
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                title = win32gui.GetWindowText(hwnd) or "Active Window"
                rect = win32gui.GetWindowRect(hwnd)

                if rect:
                    left, top, right, bottom = rect
                    screen_w, screen_h = get_screen_size()
                    
                    # Clamp coordinates
                    left = max(0, left)
                    top = max(0, top)
                    right = min(screen_w, right) if screen_w > 0 else right
                    bottom = min(screen_h, bottom) if screen_h > 0 else bottom

                    if right > left and bottom > top:
                        img = ImageGrab.grab(bbox=(left, top, right, bottom))
                        return img, title
        except Exception as e:
            print("Active Window Capture Error:", e)

    # Fallback to full screen
    full_img = capture_screen()
    return full_img, "Full Screen"


# ============================================================
# SAVE SCREENSHOT
# ============================================================

def save_screenshot(image=None, path=None):
    """
    Save a screenshot image to disk.
    If image is None, captures the current screen.
    If path is None, saves to 'data/screenshots/screenshot_YYYYMMDD_HHMMSS.png'.
    Returns status string for voice output.
    """
    try:
        if image is None:
            image = capture_screen()

        if image is None:
            return "Unable to capture screen."

        if path is None:
            screenshots_dir = os.path.join("data", "screenshots")
            os.makedirs(screenshots_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            path = os.path.join(screenshots_dir, filename)
        else:
            dir_name = os.path.dirname(path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)

        image.save(path)
        print(f"Screenshot saved to: {path}")
        return "Screenshot saved."

    except Exception as e:
        print("Save Screenshot Error:", e)
        return "Unable to save screenshot."
