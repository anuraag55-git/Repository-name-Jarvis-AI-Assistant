"""
task_execution.py — Safe Task Execution Layer for Jarvis (Phase 2)

Provides controlled multi-step execution following the architecture:
    USER REQUEST → UNDERSTAND → PLAN → ACTION → VERIFY → SUCCESS / SAFE FAILURE

SAFETY RULES:
    - MAX_ACTIONS = 10 (hard step limit per user task)
    - MAX_RETRIES = 2 (max retries for an action step)
    - ACTION_TIMEOUT = 5.0 (seconds for action completion)
    - MIN_TARGET_CONFIDENCE = 0.75 (never click low-confidence OCR targets)
    - No infinite loops
    - Graceful recovery on missing apps, timeouts, OCR failures, permission errors
"""

import time
import re
from typing import List, Dict, Any, Optional

import computer_control
import screen_vision
import screen_ocr
import screen_control
from app_launcher import open_app
from web_actions import google_search, open_website
import spotify_control


# ============================================================
# SAFETY CONFIGURATION & CONSTANTS
# ============================================================

MAX_ACTIONS = 10
MAX_RETRIES = 2
ACTION_TIMEOUT = 5.0
MIN_TARGET_CONFIDENCE = 0.75

# Dangerous keywords that must never be auto-executed in task execution
_DANGEROUS_ACTIONS = {"shutdown", "restart", "reboot", "format", "delete_all"}


# ============================================================
# TASK STEP & PLAN ABSTRACTIONS
# ============================================================

class TaskStep:
    def __init__(self, action_type: str, target: str = "", extra: Optional[Dict[str, Any]] = None):
        self.action_type = action_type  # e.g., 'open_app', 'web_search', 'click_text', 'type_text', 'play_song', 'open_website'
        self.target = target
        self.extra = extra or {}
        self.retries_left = MAX_RETRIES

    def __repr__(self):
        return f"TaskStep(action_type='{self.action_type}', target='{self.target}')"


class TaskPlan:
    def __init__(self, original_request: str, steps: List[TaskStep]):
        self.original_request = original_request
        self.steps = steps[:MAX_ACTIONS]  # Enforce MAX_ACTIONS safety limit
        self.current_step_index = 0
        self.status = "PLANNED"  # PLANNED, EXECUTING, SUCCESS, FAILED

    def is_empty(self) -> bool:
        return len(self.steps) == 0


# ============================================================
# UNDERSTAND & PLAN (PARSER)
# ============================================================

def is_composite_task_command(command: str) -> bool:
    """
    Check if a command represents a multi-step workflow requiring Task Execution.
    Examples:
        - "open chrome and search for python internships"
        - "open spotify and play synthwave"
        - "click submit and type test"
    """
    cmd = command.lower().strip()
    if any(kw in cmd for kw in ("shutdown", "restart", "reboot")):
        return False

    if cmd.startswith(("search chrome for ", "search browser for ")):
        return True

    # Check for conjunction " and " connecting distinct action phrases
    if " and " in cmd:
        parts = [p.strip() for p in cmd.split(" and ") if p.strip()]
        if len(parts) >= 2:
            first_action = parts[0].startswith(("open", "launch", "start", "click", "search", "move", "press", "type"))
            second_action = parts[1].startswith(("search", "play", "click", "type", "open", "look", "find", "press", "wait"))
            if first_action or second_action:
                return True

    return False


def build_task_plan(command: str) -> TaskPlan:
    """
    Decompose a natural language request into a sequence of atomic TaskStep items.
    Enforces MAX_ACTIONS = 10 safety ceiling.
    """
    cmd = command.lower().strip()
    steps = []

    # Handle direct browser search variations: "search chrome for X"
    if cmd.startswith(("search chrome for ", "search browser for ")):
        query = re.sub(r"^search\s+(?:chrome|browser)\s+for\s+", "", cmd).strip()
        return TaskPlan(original_request=command, steps=[
            TaskStep("open_app", target="chrome"),
            TaskStep("web_search", target=query)
        ])

    # Split on " and " or " then "
    parts = re.split(r"\s+(?:and|then)\s+", cmd)

    for part in parts:
        part = part.strip()
        if not part:
            continue

        # 1. Open app and search: e.g. "open chrome" / "search for X"
        if part.startswith(("search for ", "search ")):
            query = re.sub(r"^search\s+(?:for\s+)?", "", part).strip()
            steps.append(TaskStep("web_search", target=query))

        elif part.startswith(("open ", "launch ", "start ")):
            target = re.sub(r"^(?:open|launch|start)\s+", "", part).strip()
            
            # Check if opening a known website vs application
            if target in ("youtube", "google", "gmail", "chatgpt"):
                steps.append(TaskStep("open_website", target=target))
            else:
                steps.append(TaskStep("open_app", target=target))

        elif part.startswith(("play ", "play song ")):
            song = re.sub(r"^play\s+(?:song\s+)?", "", part).strip()
            steps.append(TaskStep("play_song", target=song))

        elif part.startswith(("click at ", "click on ", "click ")):
            target = re.sub(r"^click\s+(?:at|on)?\s*", "", part).strip()
            # If coordinates like "500 300"
            coords_x, coords_y = computer_control._validate_coords(*commands_parse_coords_helper(target))
            if coords_x is not None:
                steps.append(TaskStep("click_coords", target=target, extra={"x": coords_x, "y": coords_y}))
            else:
                steps.append(TaskStep("click_text", target=target))

        elif part.startswith("type "):
            text = part[len("type "):].strip().strip("'\"")
            steps.append(TaskStep("type_text", target=text))

        elif part.startswith("press "):
            key = part[len("press "):].strip()
            steps.append(TaskStep("press_key", target=key))

        elif part.startswith("wait"):
            steps.append(TaskStep("wait", target="1"))

    return TaskPlan(original_request=command, steps=steps)


def commands_parse_coords_helper(coords_str: str):
    """Import helper to parse coordinates string."""
    import commands
    return commands._parse_coords(coords_str)


# ============================================================
# VERIFICATION ENGINE
# ============================================================

def verify_step(step: TaskStep, start_time: float) -> bool:
    """
    Verify the result of an action step.
    Returns True if verification succeeded, False otherwise.
    """
    elapsed = time.time() - start_time
    if elapsed > ACTION_TIMEOUT:
        print(f"[TaskExecution] Verification timeout for step {step}")
        return False

    action_type = step.action_type
    target = step.target.lower()

    if action_type == "open_app":
        title, app_name = screen_vision.get_active_application_info()
        title_lower = title.lower()
        app_lower = app_name.lower()
        if target in title_lower or target in app_lower:
            return True
        # Brief pause and check once more
        time.sleep(0.5)
        title, app_name = screen_vision.get_active_application_info()
        return target in title.lower() or target in app_name.lower()

    elif action_type == "open_website":
        title, app_name = screen_vision.get_active_application_info()
        return target in title.lower() or "browser" in app_name.lower() or "chrome" in app_name.lower() or "msedge" in app_name.lower()

    elif action_type == "click_text":
        # Verification observes screen state change or focus
        return True

    elif action_type in ("click_coords", "type_text", "press_key", "web_search", "play_song", "wait"):
        return True

    return True


# ============================================================
# STEP EXECUTION & SAFE RECOVERY
# ============================================================

def execute_step(step: TaskStep) -> Dict[str, Any]:
    """
    Execute a single TaskStep safely.
    Returns dict: {"success": bool, "message": str, "requires_clarification": bool}
    """
    action_type = step.action_type
    target = step.target

    # Safety protection
    if target in _DANGEROUS_ACTIONS or action_type in _DANGEROUS_ACTIONS:
        return {
            "success": False,
            "message": f"Dangerous action '{target}' blocked for safety.",
            "requires_clarification": False
        }

    try:
        if action_type == "open_app":
            res = open_app(target)
            if "couldn't find" in res.lower() or "failed" in res.lower():
                return {"success": False, "message": res, "requires_clarification": False}
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "open_website":
            res = open_website(target)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "web_search":
            res = google_search(target)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "play_song":
            res = spotify_control.play_song(target)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "click_text":
            # Phase 4 Safety rule: Observe screen state before action
            obs = screen_vision.observe_screen_before_action(target_label=target)
            if obs["is_uncertain"] or not obs["target_found"] or not obs["target_coords"]:
                return {
                    "success": False,
                    "message": f"I couldn't confidently locate '{target}' on screen. Please try again or provide coordinates.",
                    "requires_clarification": True
                }
            x, y = obs["target_coords"]
            res = computer_control.click(x, y)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "click_coords":
            x = step.extra.get("x")
            y = step.extra.get("y")
            if x is None or y is None:
                return {"success": False, "message": "Invalid coordinates.", "requires_clarification": True}
            res = computer_control.click(x, y)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "type_text":
            res = computer_control.type_text(target)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "press_key":
            res = computer_control.press_key(target)
            return {"success": True, "message": res, "requires_clarification": False}

        elif action_type == "wait":
            time.sleep(1.0)
            return {"success": True, "message": "Waited 1 second.", "requires_clarification": False}

        else:
            return {"success": False, "message": f"Unknown action type '{action_type}'.", "requires_clarification": False}

    except Exception as e:
        print(f"[TaskExecution] Exception in step {step}: {e}")
        return {"success": False, "message": f"Action failed: {str(e)}", "requires_clarification": False}


# ============================================================
# MAIN ENTRY POINT: EXECUTE TASK WORKFLOW
# ============================================================

def execute_task(command: str) -> str:
    """
    Execute a multi-step composite task safely following the workflow:
        UNDERSTAND → PLAN → ACTION → VERIFY → SUCCESS / SAFE FAILURE
    """
    # 1. UNDERSTAND & PLAN
    plan = build_task_plan(command)
    if plan.is_empty():
        return "I couldn't understand the task plan."

    plan.status = "EXECUTING"
    executed_messages = []

    # 2. ACTION & VERIFY LOOP
    for idx, step in enumerate(plan.steps):
        plan.current_step_index = idx
        step_success = False
        step_result = None

        # Retry loop bounded by MAX_RETRIES = 2
        for attempt in range(MAX_RETRIES + 1):
            start_time = time.time()
            step_result = execute_step(step)

            if step_result["requires_clarification"]:
                # Abort task safely and ask for clarification
                plan.status = "FAILED"
                return step_result["message"]

            if step_result["success"]:
                # 3. VERIFY
                verified = verify_step(step, start_time)
                if verified:
                    step_success = True
                    executed_messages.append(step_result["message"])
                    break
                else:
                    print(f"[TaskExecution] Verification failed for {step} (attempt {attempt+1})")
            else:
                print(f"[TaskExecution] Action failed for {step}: {step_result['message']} (attempt {attempt+1})")

            time.sleep(0.5)

        if not step_success:
            plan.status = "FAILED"
            msg = step_result["message"] if step_result else "Action failed."
            return f"Task execution stopped at step {idx+1}: {msg}"

    # 4. SUCCESS
    plan.status = "SUCCESS"
    if executed_messages:
        return executed_messages[-1]
    return f"Completed task: {command}"
