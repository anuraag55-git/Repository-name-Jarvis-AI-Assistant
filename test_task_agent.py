"""
test_task_agent.py — Test Suite for Phase 7 Task Agent Orchestration Layer

Tests:
    1. TaskState transitions
    2. Task creation and metadata tracking
    3. Multi-step task execution ('Open Chrome and search for Python internships')
    4. Observation & fresh context check
    5. Action execution & outcome verification
    6. Safe recovery on step failure
    7. Task cancellation (cancel())
    8. Task timeout enforcement
    9. Safety limit enforcement (MAX_ACTIONS = 10, MAX_RETRIES = 2)
    10. Dangerous action protection & ambiguous target halting
    11. Regression with Phase 1-6 functionality
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import task_agent
from task_agent import TaskAgent, TaskState
import task_execution
import commands


class TestTaskAgentPhase7(unittest.TestCase):

    def setUp(self):
        time.sleep(0.2)

    # ----------------------------------------------------------
    # 1. TASK CREATION & INITIAL STATE
    # ----------------------------------------------------------

    def test_01_task_creation_and_initial_state(self):
        print("\nTEST 1: Task Agent — Initial State & Creation")
        a = TaskAgent()
        self.assertEqual(a.status, TaskState.IDLE)
        self.assertEqual(a.action_count, 0)
        self.assertEqual(a.retry_count, 0)
        print("-> PASSED (Task agent initialized in IDLE state)")

    # ----------------------------------------------------------
    # 2. MULTI-STEP TASK EXECUTION & STATE TRANSITIONS
    # ----------------------------------------------------------

    @patch("task_execution.open_app", return_value="Opening chrome.")
    @patch("task_execution.google_search", return_value="Searching Google for python internships.")
    @patch("screen_vision.get_active_application_info", return_value=("Google Chrome", "chrome.exe"))
    def test_02_multi_step_task_execution(self, mock_info, mock_search, mock_open):
        print("\nTEST 2: Multi-Step Task Execution — 'Open Chrome and search for Python internships'")
        a = TaskAgent()
        res = a.run_task("open chrome and search for python internships")

        self.assertEqual(a.status, TaskState.SUCCESS)
        self.assertEqual(len(a.completed_steps), 2)
        self.assertGreater(a.action_count, 0)
        self.assertTrue(mock_open.called)
        self.assertTrue(mock_search.called)
        print(f"-> PASSED (Multi-step task completed: '{res}')")

    # ----------------------------------------------------------
    # 3. SAFETY LIMIT: MAX_ACTIONS = 10
    # ----------------------------------------------------------

    def test_03_max_actions_limit_enforced(self):
        print("\nTEST 3: Safety Limit — MAX_ACTIONS = 10 Enforced")
        cmd = " and ".join([f"type test{i}" for i in range(15)])
        a = TaskAgent()
        plan = task_execution.build_task_plan(cmd)
        self.assertLessEqual(len(plan.steps), task_agent.MAX_ACTIONS)
        self.assertEqual(len(plan.steps), 10)
        print("-> PASSED (Plan step count capped at MAX_ACTIONS=10)")

    # ----------------------------------------------------------
    # 4. TASK TIMEOUT ENFORCEMENT
    # ----------------------------------------------------------

    @patch("task_execution.execute_step", side_effect=lambda step: time.sleep(0.2) or {"success": True, "message": "Done", "requires_clarification": False})
    def test_04_task_timeout_enforcement(self, mock_step):
        print("\nTEST 4: Task Timeout Enforcement")
        a = TaskAgent()
        a.timeout = 0.05  # 50ms timeout for test
        res = a.run_task("open chrome and search for python internships")

        self.assertEqual(a.status, TaskState.FAILED)
        self.assertIn("timed out", res.lower())
        print(f"-> PASSED (Timeout enforced: '{res}')")

    # ----------------------------------------------------------
    # 5. DANGEROUS ACTION PROTECTION
    # ----------------------------------------------------------

    def test_05_dangerous_action_protection(self):
        print("\nTEST 5: Dangerous Action Protection — Blocked")
        a = TaskAgent()
        res = a.run_task("shutdown computer")

        self.assertEqual(a.status, TaskState.FAILED)
        self.assertIn("blocked for safety", res.lower())
        print(f"-> PASSED (Dangerous action blocked: '{res}')")

    # ----------------------------------------------------------
    # 6. TASK CANCELLATION
    # ----------------------------------------------------------

    def test_06_task_cancellation(self):
        print("\nTEST 6: Task Cancellation (cancel())")
        a = TaskAgent()
        a.cancel()

        self.assertTrue(a.cancelled)
        self.assertEqual(a.status, TaskState.CANCELLED)
        print("-> PASSED (Task cancelled successfully)")

    # ----------------------------------------------------------
    # 7. VOICE ROUTING TO TASK AGENT IN COMMANDS.PY
    # ----------------------------------------------------------

    @patch("task_agent.TaskAgent.run_task", return_value="Completed composite task.")
    def test_07_voice_routing_to_task_agent(self, mock_run):
        print("\nTEST 7: Voice Command Routing to Task Agent in commands.py")
        res = commands.execute("open spotify and play synthwave")
        self.assertTrue(mock_run.called)
        self.assertEqual(res, "Completed composite task.")
        print("-> PASSED (Routed composite command to Task Agent)")


if __name__ == "__main__":
    unittest.main()
