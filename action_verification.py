"""
action_verification.py — Phase 6 Action Verification Layer for Jarvis

Architecture:
    perform_action() → observe_after_action() → verify_expected_state() → SUCCESS / FAILED / UNCERTAIN

VERIFICATION RULES:
    - Never claim success when verification is uncertain.
    - If outcome cannot be conclusively proven, return status="UNCERTAIN".
    - Safe retry loop bounded by MAX_RETRIES = 2.
    - Always re-observes screen before retrying; never reuses stale coordinates.
"""

import time
from typing import Dict, Any, Callable, Optional, Tuple

import screen_vision
import target_resolver

MAX_RETRIES = 2
ACTION_TIMEOUT = 5.0


def verify_action_outcome(
    action_type: str,
    target: str,
    pre_obs: Dict[str, Any],
    post_obs: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Verify whether an action achieved its expected post-state.

    Returns dict:
        {
            "status": "SUCCESS" | "FAILED" | "UNCERTAIN",
            "verified": bool,
            "message": str
        }
    """
    action_clean = action_type.lower().strip()
    target_clean = target.lower().strip()

    post_app = post_obs.get("application", "").lower()
    post_title = post_obs.get("window_title", "").lower()
    post_text = post_obs.get("ocr_text", "").lower()
    post_conf = post_obs.get("confidence_info", {}).get("confidence_score", 0.0)

    # 1. APPLICATION LAUNCH / SWITCH VERIFICATION
    if action_clean in ("open_app", "switch_app", "launch_app"):
        if target_clean in post_title or target_clean in post_app:
            return {
                "status": "SUCCESS",
                "verified": True,
                "message": f"Successfully verified application '{target}' is open and active."
            }
        # Secondary check: wait brief moment and re-check active app
        time.sleep(0.5)
        title, app_name = screen_vision.get_active_application_info()
        if target_clean in title.lower() or target_clean in app_name.lower():
            return {
                "status": "SUCCESS",
                "verified": True,
                "message": f"Successfully verified application '{target}' is active."
            }
        return {
            "status": "FAILED",
            "verified": False,
            "message": f"Failed to verify application '{target}'. Active application is '{app_name}' ({title})."
        }

    # 2. ACTIVE WINDOW VERIFICATION
    elif action_clean in ("active_window", "window_focus"):
        if target_clean in post_title:
            return {
                "status": "SUCCESS",
                "verified": True,
                "message": f"Verified window '{target}' is active."
            }
        return {
            "status": "FAILED",
            "verified": False,
            "message": f"Window '{target}' is not active."
        }

    # 3. TARGET CLICK / UI CHANGE VERIFICATION
    elif action_clean in ("click_text", "click_target", "safe_click"):
        pre_text = pre_obs.get("ocr_text", "").lower()
        # If screen text changed or window updated, click succeeded
        if post_obs.get("timestamp", 0) > pre_obs.get("timestamp", 0) and (post_text != pre_text or post_title != pre_obs.get("window_title", "").lower()):
            return {
                "status": "SUCCESS",
                "verified": True,
                "message": f"Verified click on target '{target}'."
            }
        # If confidence is low or text unchanged, state is UNCERTAIN
        if post_conf < 0.5:
            return {
                "status": "UNCERTAIN",
                "verified": False,
                "message": f"I performed the action, but I couldn't verify the result for '{target}'."
            }
        return {
            "status": "UNCERTAIN",
            "verified": False,
            "message": f"I performed the action, but I couldn't verify the result for '{target}'."
        }

    # 4. WEBSITES & SEARCH VERIFICATION
    elif action_clean in ("open_website", "web_search"):
        if any(b in post_app for b in ("chrome", "msedge", "firefox", "browser")) or target_clean in post_title:
            return {
                "status": "SUCCESS",
                "verified": True,
                "message": f"Verified website/search for '{target}'."
            }
        return {
            "status": "UNCERTAIN",
            "verified": False,
            "message": f"I performed the action, but I couldn't verify the result for '{target}'."
        }

    # Default fallback state
    return {
        "status": "UNCERTAIN",
        "verified": False,
        "message": f"I performed the action, but I couldn't verify the result for '{target}'."
    }


def execute_action_with_verification(
    action_func: Callable[[], str],
    action_type: str,
    target: str,
    max_retries: int = MAX_RETRIES
) -> Dict[str, Any]:
    """
    Execute an action function safely with post-observation and state verification.
    Retries up to max_retries with fresh screen observations. Never reuses stale coordinates.

    Returns dict:
        {
            "status": "SUCCESS" | "FAILED" | "UNCERTAIN",
            "action_message": str,
            "verification_message": str,
            "attempts": int
        }
    """
    attempt = 0
    last_verification = None

    while attempt <= max_retries:
        attempt += 1

        # 1. OBSERVE BEFORE ACTION
        pre_obs = screen_vision.collect_screen_context()

        # 2. PERFORM ACTION
        action_msg = action_func()
        if "failed" in action_msg.lower() or "couldn't" in action_msg.lower() or "blocked" in action_msg.lower():
            return {
                "status": "FAILED",
                "action_message": action_msg,
                "verification_message": f"Action failed on attempt {attempt}: {action_msg}",
                "attempts": attempt
            }

        # 3. OBSERVE AFTER ACTION
        time.sleep(0.4)
        post_obs = screen_vision.collect_screen_context()

        # 4. VERIFY
        ver = verify_action_outcome(action_type, target, pre_obs, post_obs)
        last_verification = ver

        if ver["status"] == "SUCCESS":
            return {
                "status": "SUCCESS",
                "action_message": action_msg,
                "verification_message": ver["message"],
                "attempts": attempt
            }

        if ver["status"] == "UNCERTAIN":
            # State cannot be proven — return UNCERTAIN state safely rather than retrying indefinitely
            return {
                "status": "UNCERTAIN",
                "action_message": action_msg,
                "verification_message": ver["message"],
                "attempts": attempt
            }

        # If FAILED and attempt < max_retries: pause and retry with fresh screen observation
        if attempt <= max_retries:
            print(f"[ActionVerification] Attempt {attempt} failed: {ver['message']}. Re-observing screen before retry...")
            time.sleep(0.5)

    return {
        "status": "FAILED",
        "action_message": action_msg if 'action_msg' in locals() else "Action failed.",
        "verification_message": last_verification["message"] if last_verification else "Verification failed after retries.",
        "attempts": attempt
    }
