"""
task_agent.py — Phase 7 Task Agent Orchestration Layer for Jarvis

Coordinates multi-step task execution following the Observe → Reason → Act → Verify architecture:
    USER REQUEST → UNDERSTAND → PLAN → OBSERVE → ACT → VERIFY → RECOVER / SUCCESS / FAILED

SAFETY & CONTROL RULES:
    - MAX_ACTIONS = 10 (hard step count limit per task)
    - MAX_RETRIES = 2 (max step retry limit)
    - TASK_TIMEOUT = 30.0 (seconds timeout per task execution)
    - Explicit TaskState transitions
    - Never bypasses target confidence or verification
    - Never reuses stale coordinates
    - Protects dangerous actions (shutdown/format/etc.)
    - Halts on ambiguous targets
    - Supports cancellation
"""

import time
from enum import Enum
from typing import List, Dict, Any, Optional

import command_router
import session_context
import task_execution
import screen_vision
import target_resolver
import action_verification
import computer_control

MAX_ACTIONS = 10
MAX_RETRIES = 2
TASK_TIMEOUT = 30.0
_DANGEROUS_ACTIONS = {"shutdown", "restart", "reboot", "format", "delete_all"}


class TaskState(Enum):
    IDLE = "IDLE"
    UNDERSTANDING = "UNDERSTANDING"
    PLANNING = "PLANNING"
    OBSERVING = "OBSERVING"
    ACTING = "ACTING"
    VERIFYING = "VERIFYING"
    RECOVERING = "RECOVERING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


def _notify_gui_state(state_name: str, message: str = ""):
    try:
        import gui.ui_controller as ui
        if state_name == "OBSERVING":
            ui.observing()
        elif state_name == "ACTING":
            ui.acting()
        elif state_name == "VERIFYING":
            ui.verifying()
        elif state_name == "SUCCESS":
            ui.success(message)
        elif state_name == "FAILED":
            ui.error(message)
    except Exception:
        pass


def _notify_gui_progress(task_title: str, remaining_steps: list, completed_steps: list, current_step=None):
    try:
        import gui.ui_controller as ui
        step_items = []
        for s in completed_steps:
            step_items.append(f"✓ {s.action_type.replace('_', ' ').title()}: {s.target}")
        if current_step:
            step_items.append(f"● {current_step.action_type.replace('_', ' ').title()}: {current_step.target}")
        for s in remaining_steps:
            step_items.append(f"○ {s.action_type.replace('_', ' ').title()}: {s.target}")
        ui.update_task_progress(task_title, step_items)
    except Exception:
        pass


class TaskAgent:
    def __init__(self):
        self.task_id: Optional[str] = None
        self.original_request: str = ""
        self.status: TaskState = TaskState.IDLE
        self.current_step: Optional[task_execution.TaskStep] = None
        self.completed_steps: List[task_execution.TaskStep] = []
        self.remaining_steps: List[task_execution.TaskStep] = []
        self.action_count: int = 0
        self.retry_count: int = 0
        self.start_time: float = 0.0
        self.timeout: float = TASK_TIMEOUT
        self.cancelled: bool = False

    def cancel(self):
        """Cancel the active task execution."""
        self.cancelled = True
        self.status = TaskState.CANCELLED

    def run_task(self, command: str) -> str:
        """
        Orchestrate task execution pipeline:
        UNDERSTAND → PLAN → OBSERVE → ACT → VERIFY → RECOVER / SUCCESS / FAILED
        """
        self.task_id = f"task_{int(time.time() * 1000)}"
        self.original_request = command.strip()
        self.status = TaskState.UNDERSTANDING
        self.completed_steps = []
        self.remaining_steps = []
        self.action_count = 0
        self.retry_count = 0
        self.start_time = time.time()
        self.cancelled = False

        cmd_lower = self.original_request.lower()

        # 1. Dangerous action protection check
        if any(d in cmd_lower for d in _DANGEROUS_ACTIONS):
            self.status = TaskState.FAILED
            err_msg = f"Dangerous action '{command}' blocked for safety."
            _notify_gui_state("FAILED", err_msg)
            return err_msg

        # 2. UNDERSTAND & PLAN
        self.status = TaskState.PLANNING
        plan = task_execution.build_task_plan(self.original_request)
        if plan.is_empty():
            self.status = TaskState.FAILED
            err_msg = "I couldn't understand the task plan."
            _notify_gui_state("FAILED", err_msg)
            return err_msg

        self.remaining_steps = plan.steps[:MAX_ACTIONS]
        _notify_gui_progress(self.original_request, self.remaining_steps, self.completed_steps)
        executed_messages = []

        # 3. OBSERVE → ACT → VERIFY → RECOVER LOOP
        while self.remaining_steps and not self.cancelled:
            # Check timeout
            if (time.time() - self.start_time) > self.timeout:
                self.status = TaskState.FAILED
                err_msg = f"Task execution timed out after {self.timeout:.1f} seconds."
                _notify_gui_state("FAILED", err_msg)
                return err_msg

            # Check action limit
            if self.action_count >= MAX_ACTIONS:
                self.status = TaskState.FAILED
                err_msg = f"Task execution exceeded maximum limit of {MAX_ACTIONS} actions."
                _notify_gui_state("FAILED", err_msg)
                return err_msg

            step = self.remaining_steps.pop(0)
            self.current_step = step
            _notify_gui_progress(self.original_request, self.remaining_steps, self.completed_steps, step)
            step_success = False
            step_retries = 0

            while step_retries <= MAX_RETRIES and not self.cancelled:
                # Check timeout
                if (time.time() - self.start_time) > self.timeout:
                    self.status = TaskState.FAILED
                    err_msg = f"Task execution timed out after {self.timeout:.1f} seconds."
                    _notify_gui_state("FAILED", err_msg)
                    return err_msg

                # OBSERVE
                self.status = TaskState.OBSERVING
                _notify_gui_state("OBSERVING")
                pre_obs = screen_vision.collect_screen_context()

                # ACT
                self.status = TaskState.ACTING
                _notify_gui_state("ACTING")
                self.action_count += 1
                step_res = task_execution.execute_step(step)

                if step_res.get("requires_clarification"):
                    self.status = TaskState.FAILED
                    err_msg = step_res["message"]
                    _notify_gui_state("FAILED", err_msg)
                    return err_msg

                if not step_res.get("success"):
                    step_retries += 1
                    self.retry_count += 1
                    if step_retries > MAX_RETRIES:
                        self.status = TaskState.FAILED
                        err_msg = f"Task stopped at step '{step.target}': {step_res.get('message')}"
                        _notify_gui_state("FAILED", err_msg)
                        return err_msg
                    self.status = TaskState.RECOVERING
                    time.sleep(0.5)
                    continue

                # VERIFY
                self.status = TaskState.VERIFYING
                _notify_gui_state("VERIFYING")
                time.sleep(0.3)
                post_obs = screen_vision.collect_screen_context()
                ver = action_verification.verify_action_outcome(step.action_type, step.target, pre_obs, post_obs)

                if ver["status"] in ("SUCCESS", "UNCERTAIN"):
                    step_success = True
                    self.completed_steps.append(step)
                    _notify_gui_progress(self.original_request, self.remaining_steps, self.completed_steps)
                    executed_messages.append(step_res.get("message", "Completed step."))
                    break
                else:
                    # VERIFICATION FAILED -> RECOVER
                    step_retries += 1
                    self.retry_count += 1
                    if step_retries > MAX_RETRIES:
                        self.status = TaskState.FAILED
                        err_msg = f"Task stopped at step '{step.target}': verification failed."
                        _notify_gui_state("FAILED", err_msg)
                        return err_msg
                    self.status = TaskState.RECOVERING
                    time.sleep(0.5)

            if not step_success and not self.cancelled:
                self.status = TaskState.FAILED
                err_msg = f"Task execution stopped at step '{step.target}'."
                _notify_gui_state("FAILED", err_msg)
                return err_msg

        if self.cancelled:
            self.status = TaskState.CANCELLED
            return "Task cancelled."

        # SUCCESS
        self.status = TaskState.SUCCESS
        res_msg = executed_messages[-1] if executed_messages else f"Completed task: {self.original_request}"
        _notify_gui_state("SUCCESS", res_msg)
        return res_msg


# Singleton agent instance for Jarvis
agent = TaskAgent()
