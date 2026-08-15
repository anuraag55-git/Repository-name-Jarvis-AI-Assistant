"""
screen_vision.py — Advanced Screen Intelligence for Jarvis (Phase 4)

Provides structured screen context, active application detection, UI text extraction,
confidence metrics, context freshness tracking, and pre-action observation for task execution.

SAFE SCREEN OBSERVATION RULES:
    - Never claim OCR can understand graphical elements that it cannot detect.
    - No unrestricted autonomous clicking.
    - Explicit confidence scores and uncertainty states (is_uncertain=True when OCR fails/empty).
    - Preserves Computer Control 1.0/2.0 and Screen 1.0/1.1 functionality.
"""

import time
import re
from typing import Dict, Any, Optional

import psutil
import screen_control
import screen_ocr
from ai_brain import ask_ai_with_screen_context

try:
    import win32gui
    import win32process
except ImportError:
    win32gui = None
    win32process = None


# ============================================================
# ACTIVE APPLICATION & WINDOW DETECTION
# ============================================================

def get_active_application_info():
    """
    Determine foreground active window title and process application name.
    Returns tuple: (window_title, app_name)
    """
    title = "Unknown Window"
    app_name = "Unknown Application"

    if win32gui is not None:
        try:
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                title = win32gui.GetWindowText(hwnd) or "Unknown Window"
                if win32process is not None:
                    _, pid = win32process.GetWindowThreadProcessId(hwnd)
                    if pid:
                        try:
                            proc = psutil.Process(pid)
                            app_name = proc.name()
                        except Exception:
                            app_name = "Unknown Application"
        except Exception as e:
            print("Active App Lookup Error:", e)

    return title, app_name


# ============================================================
# USEFUL UI TEXT EXTRACTOR
# ============================================================

_UI_KEYWORDS = [
    "file", "edit", "view", "help", "settings", "tools", "window",
    "run", "debug", "terminal", "search", "find", "open", "save",
    "cancel", "submit", "ok", "yes", "no", "error", "warning", "failed",
    "button", "menu", "tab", "input", "options", "close"
]


def extract_useful_ui_text(lines):
    """
    Filter OCR text lines to identify high-value UI elements (menus, buttons, headers, errors).
    Returns list of useful UI text strings.
    """
    useful = []
    for line in lines:
        text = line.get("text", "").strip() if isinstance(line, dict) else str(line).strip()
        if not text:
            continue
        text_lower = text.lower()
        if any(kw in text_lower for kw in _UI_KEYWORDS) or len(text) < 30:
            useful.append(text)
    return useful[:20]


# ============================================================
# COLLECT ENRICHED STRUCTURED SCREEN CONTEXT
# ============================================================

def collect_screen_context(image=None, max_lines=40, max_chars=1200):
    """
    Gather enriched structured screen context:
    - Screen resolution
    - Active application & window title
    - Visible OCR text & structured lines
    - Useful UI text elements
    - Confidence information & uncertainty flag
    - Timestamp & freshness metrics
    Returns structured context dictionary.
    """
    now = time.time()
    width, height = screen_control.get_screen_size()
    window_title, app_name = get_active_application_info()

    # Perform in-memory OCR
    ocr_data = screen_ocr.extract_ocr_data(image=image)
    raw_lines = ocr_data.get("lines", [])
    ocr_error = ocr_data.get("error")

    ocr_lines = []
    total_chars = 0

    for line in raw_lines:
        line_text = line.get("text", "").strip() if isinstance(line, dict) else str(line).strip()
        if line_text:
            if len(ocr_lines) >= max_lines or (total_chars + len(line_text)) > max_chars:
                break
            ocr_lines.append(line_text)
            total_chars += len(line_text)

    ocr_text = "\n".join(ocr_lines)
    word_count = len(ocr_text.split())
    useful_ui = extract_useful_ui_text(raw_lines)

    # Compute confidence metrics
    has_text = word_count > 0
    is_uncertain = (word_count == 0) or bool(ocr_error)

    if ocr_error:
        confidence_score = 0.0
    elif word_count > 15:
        confidence_score = 0.95
    elif word_count > 0:
        confidence_score = 0.70
    else:
        confidence_score = 0.0

    return {
        "application": app_name,
        "window_title": window_title,
        "screen_resolution": {
            "width": width,
            "height": height
        },
        "ocr_text": ocr_text,
        "word_count": word_count,
        "ocr_lines": ocr_lines,
        "useful_ui_text": useful_ui,
        "confidence_info": {
            "confidence_score": confidence_score,
            "has_text": has_text,
            "is_uncertain": is_uncertain,
            "ocr_error": ocr_error
        },
        "timestamp": now,
        "elements": []
    }


# ============================================================
# CONTEXT FRESHNESS CHECK
# ============================================================

def is_context_fresh(context: Dict[str, Any], max_age: float = 5.0) -> bool:
    """
    Return True if the context timestamp is within max_age seconds of current time.
    """
    if not context or "timestamp" not in context:
        return False
    age = time.time() - context["timestamp"]
    return 0 <= age <= max_age


# ============================================================
# PRE-ACTION SCREEN OBSERVATION INTERFACE
# ============================================================

def observe_screen_before_action(target_label: Optional[str] = None) -> Dict[str, Any]:
    """
    Safe screen-observation interface for task_execution.py.
    Observes current screen state, window title, OCR confidence, and target presence before executing an action.

    Returns dict:
        {
            "context": Dict,
            "target_found": bool,
            "target_confidence": float,
            "target_coords": Tuple[int, int] or None,
            "is_uncertain": bool,
            "is_fresh": bool
        }
    """
    import computer_control

    ctx = collect_screen_context()
    fresh = is_context_fresh(ctx)
    target_found = False
    target_conf = 0.0
    target_coords = None

    if target_label:
        target_info = computer_control.find_text_target(target_label)
        if target_info:
            target_found = True
            target_conf = target_info.get("confidence", 0.0)
            target_coords = (target_info.get("x"), target_info.get("y"))

    is_uncertain = ctx["confidence_info"]["is_uncertain"] or (target_label is not None and not target_found)

    return {
        "context": ctx,
        "target_found": target_found,
        "target_confidence": target_conf,
        "target_coords": target_coords,
        "is_uncertain": is_uncertain,
        "is_fresh": fresh
    }


# ============================================================
# FORMAT CONTEXT FOR LLM PROMPT
# ============================================================

def format_context_for_llm(context: Dict[str, Any]) -> str:
    """
    Convert structured context dictionary into a clean string payload for the LLM.
    """
    app = context.get("application", "Unknown")
    title = context.get("window_title", "Unknown Window")
    res = context.get("screen_resolution", {})
    res_str = f"{res.get('width', 0)}x{res.get('height', 0)}"
    ocr_lines = context.get("ocr_lines", [])
    useful_ui = context.get("useful_ui_text", [])
    conf = context.get("confidence_info", {}).get("confidence_score", 0.0)

    if ocr_lines:
        formatted_lines = "\n".join([f"- {line}" for line in ocr_lines])
    else:
        formatted_lines = "(No visible text detected on screen)"

    ui_str = ", ".join(useful_ui[:10]) if useful_ui else "None"

    return (
        f"Active Application: {app}\n"
        f"Active Window Title: {title}\n"
        f"Screen Resolution: {res_str}\n"
        f"OCR Confidence Score: {conf:.2f}\n"
        f"Extracted UI Elements: {ui_str}\n"
        f"Visible Screen Text (OCR):\n{formatted_lines}"
    )


# ============================================================
# MAIN ENTRY POINT: ANALYZE SCREEN
# ============================================================

def analyze_screen(question: str, image=None) -> str:
    """
    Main entry point for Screen Recognition 2.0 & 3.0.
    Collects on-demand screen context and invokes LLM visual reasoning.
    Does NOT save images to disk or run background monitoring.
    """
    question_lower = question.lower().strip()

    # Check for pure graphical queries (charts, drawings, photos)
    is_pure_graphical_query = any(kw in question_lower for kw in [
        "chart", "graph", "drawing", "picture on my screen", "photo on my screen", "color of"
    ])

    context_dict = collect_screen_context(image=image)
    context_str = format_context_for_llm(context_dict)

    if is_pure_graphical_query and not context_dict.get("ocr_text"):
        return (
            "I can read visible text, application titles, and screen layouts, "
            "but full graphical chart or image visual analysis is not yet available."
        )

    print(f"[Screen Vision] Reasoning over screen context for query: '{question}'")
    return ask_ai_with_screen_context(question, context_str)
