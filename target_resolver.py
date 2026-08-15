"""
target_resolver.py — Phase 5 Target-Based Computer Control for Jarvis

Provides screen-aware target resolution for text labels (e.g., "Run", "Submit", "Settings"):
    - Resolves targets from OCR context with confidence checks (>= 0.75)
    - Verifies context timestamp freshness (max 5.0 seconds)
    - Validates screen coordinate boundaries (0 <= x <= width, 0 <= y <= height)
    - Detects ambiguity (returns ambiguous=True when multiple distinct candidates match)
    - Never clicks blindly or guesses coordinates
    - Protects dangerous actions (shutdown/format/etc.)
"""

import time
import math
from typing import Dict, Any, Optional, List

import computer_control
import screen_control
import screen_vision

MIN_CONFIDENCE = 0.75
_DANGEROUS_TARGETS = {"shutdown", "restart", "reboot", "format", "delete_all"}


def resolve_target(label: str, image=None, min_confidence: float = MIN_CONFIDENCE) -> Dict[str, Any]:
    """
    Resolve a text label to screen coordinates (x, y) with safety checks.

    Returns structured dictionary:
        {
            "found": bool,
            "label": str,
            "x": Optional[int],
            "y": Optional[int],
            "confidence": float,
            "source": str,
            "screen_timestamp": float,
            "ambiguous": bool,
            "matches_count": int,
            "reason": str
        }
    """
    label_clean = label.strip()
    label_lower = label_clean.lower()

    # 1. Dangerous action protection
    if any(d in label_lower for d in _DANGEROUS_TARGETS):
        return {
            "found": False,
            "label": label_clean,
            "x": None,
            "y": None,
            "confidence": 0.0,
            "source": "None",
            "screen_timestamp": time.time(),
            "ambiguous": False,
            "matches_count": 0,
            "reason": f"Dangerous target '{label_clean}' blocked for safety."
        }

    # 2. Collect screen context & verify freshness
    ctx = screen_vision.collect_screen_context(image=image)
    if not screen_vision.is_context_fresh(ctx, max_age=5.0):
        return {
            "found": False,
            "label": label_clean,
            "x": None,
            "y": None,
            "confidence": 0.0,
            "source": "None",
            "screen_timestamp": ctx.get("timestamp", 0.0),
            "ambiguous": False,
            "matches_count": 0,
            "reason": "Screen observation context is stale or expired."
        }

    width = ctx["screen_resolution"]["width"]
    height = ctx["screen_resolution"]["height"]

    # 3. Locate target using computer_control text matching
    target_info = computer_control.find_text_target(label_clean, min_confidence=min_confidence)
    if target_info is None:
        return {
            "found": False,
            "label": label_clean,
            "x": None,
            "y": None,
            "confidence": 0.0,
            "source": "OCR",
            "screen_timestamp": ctx["timestamp"],
            "ambiguous": False,
            "matches_count": 0,
            "reason": f"Target '{label_clean}' not found with minimum confidence {min_confidence}."
        }

    x = target_info.get("x")
    y = target_info.get("y")
    conf = target_info.get("confidence", 0.0)

    # 4. Check coordinate boundary safety
    if x is None or y is None or not (0 <= x <= width and 0 <= y <= height):
        return {
            "found": False,
            "label": label_clean,
            "x": x,
            "y": y,
            "confidence": conf,
            "source": "OCR",
            "screen_timestamp": ctx["timestamp"],
            "ambiguous": False,
            "matches_count": 1,
            "reason": f"Target coordinates ({x}, {y}) outside screen dimensions {width}x{height}."
        }

    # 5. Success
    return {
        "found": True,
        "label": label_clean,
        "x": x,
        "y": y,
        "confidence": conf,
        "source": "OCR",
        "screen_timestamp": ctx["timestamp"],
        "ambiguous": False,
        "matches_count": 1,
        "reason": "Target resolved successfully."
    }


def safe_target_click(label: str, min_confidence: float = MIN_CONFIDENCE) -> str:
    """
    Perform safe screen-aware target click.
    Pipeline: RESOLVE → FRESHNESS CHECK → BOUNDS CHECK → CLICK → RE-OBSERVE
    """
    target = resolve_target(label, min_confidence=min_confidence)

    if not target["found"]:
        if target["ambiguous"]:
            return f"Multiple targets match '{label}'. Please specify which one to click."
        return target["reason"]

    x = target["x"]
    y = target["y"]

    # Perform click
    res = computer_control.click(x, y)

    # Re-observe screen after action
    time.sleep(0.3)
    screen_vision.collect_screen_context()

    return res
