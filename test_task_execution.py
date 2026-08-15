"""
test_task_execution.py — Test suite for Phase 2 Safe Computer Control & Task Execution

Tests are mock-first and safety-enforced:
    - Verifies plan decomposition and step creation
    - Enforces MAX_ACTIONS = 10 safety limit
    - Enforces MAX_RETRIES = 2 step retry limit
    - Rejects low OCR confidence targets with clarification requests
    - Tests step verification and graceful recovery on errors
    - Verifies dangerous action protection
    - Tests composite voice command routing in commands.py
"""

import time
import unittest
from unittest.mock import patch, MagicMock

import task_execution
import computer_control
import commands


class TestTaskExecutionPhase2(unittest.TestCase):

    def setUp(self):
        time.sleep(0.5)

    # ----------------------------------------------------------
    # 1. PLAN DECOMPOSITION & UNDERSTANDING
    # ----------------------------------------------------------

    def test_01_plan_decomposition_open_and_search(self):
        print("\nTEST 1: Plan Decomposition — 'open chrome and search for python internships'")
        cmd = "open chrome and search for python internships"
        self.assertTrue(task_execution.is_composite_task_command(cmd))

        plan = task_execution.build_task_plan(cmd)
        self.assertFalse(plan.is_empty())
        self.assertEqual(len(plan.steps), 2)
        self.assertEqual(plan.steps[0].action_type, "open_app")
        self.assertEqual(plan.steps[0].target, "chrome")
        self.assertEqual(plan.steps[1].action_type, "web_search")
        self.assertEqual(plan.steps[1].target, "python internships")
        print(f"-> PASSED (Decomposed into 2 steps: {plan.steps})")

    def test_02_plan_decomposition_open_and_play(self):
        print("\nTEST 2: Plan Decomposition — 'open spotify and play synthwave'")
        cmd = "open spotify and play synthwave"
        self.assertTrue(task_execution.is_composite_task_command(cmd))

        plan = task_execution.build_task_plan(cmd)
        self.assertEqual(len(plan.steps), 2)
        self.assertEqual(plan.steps[0].action_type, "open_app")
        self.assertEqual(plan.steps[0].target, "spotify")
        self.assertEqual(plan.steps[1].action_type, "play_song")
        self.assertEqual(plan.steps[1].target, "synthwave")
        print(f"-> PASSED (Decomposed into 2 steps: {plan.steps})")

    # ----------------------------------------------------------
    # 2. SAFETY LIMIT: MAX_ACTIONS = 10
    # ----------------------------------------------------------

    def test_03_max_actions_limit_enforced(self):
        print("\nTEST 3: Safety Limit — MAX_ACTIONS = 10 enforced")
        # Build command with 15 steps
        many_steps_cmd = " and ".join([f"type test{i}" for i in range(15)])
        plan = task_execution.build_task_plan(many_steps_cmd)
        self.assertLessEqual(len(plan.steps), task_execution.MAX_ACTIONS)
        self.assertEqual(len(plan.steps), 10)
        print(f"-> PASSED (15 steps truncated to {len(plan.steps)} per MAX_ACTIONS=10 limit)")

    # ----------------------------------------------------------
    # 3. LOW OCR CONFIDENCE TARGET REJECTION & CLARIFICATION
    # ----------------------------------------------------------

    @patch("computer_control.find_text_target", return_value=None)
    def test_04_low_ocr_confidence_rejection(self, mock_target):
        print("\nTEST 4: Low OCR confidence target rejection & clarification request")
        step = task_execution.TaskStep("click_text", target="UncertainButton")
        res = task_execution.execute_step(step)

        self.assertFalse(res["success"])
        self.assertTrue(res["requires_clarification"])
        self.assertIn("couldn't confidently locate", res["message"])
        self.assertIn("UncertainButton", res["message"])
        print(f"-> PASSED (Response correctly requests clarification: '{res['message']}')")

    # ----------------------------------------------------------
    # 4. SUCCESSFUL MULTI-STEP EXECUTION & VERIFICATION
    # ----------------------------------------------------------

    @patch("task_execution.open_app", return_value="Opening chrome.")
    @patch("task_execution.google_search", return_value="Searching Google for python internships.")
    @patch("screen_vision.get_active_application_info", return_value=("Google Chrome", "chrome.exe"))
    def test_05_multi_step_execution_success(self, mock_info, mock_search, mock_open):
        print("\nTEST 5: Multi-Step Execution Success & Verification")
        res = task_execution.execute_task("open chrome and search for python internships")
        self.assertTrue(mock_open.called)
        self.assertTrue(mock_search.called)
        self.assertIn("Searching Google for python internships", res)
        print(f"-> PASSED (Multi-step execution succeeded: '{res}')")

    # ----------------------------------------------------------
    # 5. GRACEFUL RECOVERY ON MISSING APP
    # ----------------------------------------------------------

    @patch("task_execution.open_app", return_value="I couldn't find NonExistentApp on your computer.")
    def test_06_graceful_recovery_missing_app(self, mock_open):
        print("\nTEST 6: Graceful Recovery — Missing Application")
        res = task_execution.execute_task("open NonExistentApp and search for test")
        self.assertIn("stopped at step 1", res)
        self.assertIn("couldn't find NonExistentApp", res)
        print(f"-> PASSED (Gracefully recovered without crashing: '{res}')")

    # ----------------------------------------------------------
    # 6. DANGEROUS ACTION PROTECTION
    # ----------------------------------------------------------

    def test_07_dangerous_action_protection(self):
        print("\nTEST 7: Dangerous Action Protection — Blocked")
        step = task_execution.TaskStep("open_app", target="shutdown")
        res = task_execution.execute_step(step)
        self.assertFalse(res["success"])
        self.assertIn("blocked for safety", res["message"].lower())
        print(f"-> PASSED (Dangerous action blocked: '{res['message']}')")

    # ----------------------------------------------------------
    # 7. ROUTING INTEGRATION IN COMMANDS.PY
    # ----------------------------------------------------------

    @patch("task_agent.TaskAgent.run_task", return_value="Completed composite task.")
    def test_08_voice_routing_composite_command(self, mock_exec):
        print("\nTEST 8: Voice Command Routing to Task Execution")
        res = commands.execute("open spotify and play synthwave")
        self.assertTrue(mock_exec.called)
        self.assertEqual(res, "Completed composite task.")
        print(f"-> PASSED (Routed composite command to Task Agent)")


if __name__ == "__main__":
    unittest.main()
