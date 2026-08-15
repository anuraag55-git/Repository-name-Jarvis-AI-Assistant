"""
test_contextual_intelligence.py — Test Suite for Phase 3 Contextual Application Intelligence

Tests:
    1. Short-term follow-up resolution (Spotify play, volume adjust, browser search after open)
    2. Context TTL expiration (120s limit auto-clears stale context)
    3. Ambiguity handling (asks for clarification when context is missing or ambiguous)
    4. Active application status queries ('what application am I using', 'what is currently open')
    5. Application switching ('switch to Spotify', 'switch to Chrome')
    6. Non-persistence check (verifies session context is never written to memory.json)
"""

import time
import unittest
from unittest.mock import patch, MagicMock

from session_context import SessionContext, session
import commands
from memory import Memory


class TestContextualIntelligencePhase3(unittest.TestCase):

    def setUp(self):
        session.clear()
        time.sleep(0.3)

    def tearDown(self):
        session.clear()

    # ----------------------------------------------------------
    # 1. SHORT-TERM FOLLOW-UP RESOLUTION
    # ----------------------------------------------------------

    def test_01_spotify_open_and_play_followup(self):
        print("\nTEST 1: Contextual Follow-up — 'Open Spotify' -> 'Play synthwave'")
        session.record_assistant("Opening spotify.", action="app_open", detail={"app": "spotify"})

        followup = session.resolve_followup("play synthwave")
        self.assertEqual(followup, "play synthwave")

        followup_fav = session.resolve_followup("play my favorite song")
        self.assertEqual(followup_fav, "play my favorite song")
        print(f"-> PASSED (Spotify follow-up resolved cleanly: '{followup}')")

    def test_02_volume_set_and_make_louder_followup(self):
        print("\nTEST 2: Contextual Follow-up — 'Set volume to 40' -> 'Make it louder'")
        session.record_assistant("Volume set to 40%.", action="volume", detail={"level": 40})

        followup = session.resolve_followup("make it louder")
        self.assertEqual(followup, "increase volume")

        followup_down = session.resolve_followup("make it quieter")
        self.assertEqual(followup_down, "decrease volume")
        print(f"-> PASSED (Volume follow-up resolved: '{followup}')")

    def test_03_chrome_open_and_search_followup(self):
        print("\nTEST 3: Contextual Follow-up — 'Open Chrome' -> 'Search for Python internships'")
        session.record_assistant("Opening chrome.", action="app_open", detail={"app": "chrome"})

        followup = session.resolve_followup("search for Python internships")
        self.assertEqual(followup.lower(), "search google for python internships")
        print(f"-> PASSED (Browser search follow-up resolved: '{followup}')")

    # ----------------------------------------------------------
    # 2. TIME-BASED CONTEXT EXPIRY (TTL = 120s)
    # ----------------------------------------------------------

    def test_04_context_ttl_expiration(self):
        print("\nTEST 4: Context Expiry — Action context auto-expires after TTL (120s)")
        session.record_assistant("Opening spotify.", action="app_open", detail={"app": "spotify"})
        self.assertFalse(session.is_expired())

        # Simulate 121 seconds passing
        session.last_action_timestamp = time.time() - 121.0
        self.assertTrue(session.is_expired())

        # Attempt follow-up after expiration
        followup = session.resolve_followup("play synthwave")
        self.assertIsNone(followup)
        self.assertIsNone(session.last_action)
        print("-> PASSED (Expired context invalidated successfully)")

    # ----------------------------------------------------------
    # 3. AMBIGUITY HANDLING & CLARIFICATION
    # ----------------------------------------------------------

    def test_05_ambiguity_clarification_request(self):
        print("\nTEST 5: Ambiguity Protection — Asks for clarification when context is missing/expired")
        res = session.resolve_followup("do it")
        self.assertEqual(res, "CLARIFICATION_REQUIRED")

        # Test full command execution response
        resp = commands.execute("do it")
        self.assertIn("clarify which application or action", resp.lower())
        print(f"-> PASSED (Ambiguous request response: '{resp}')")

    # ----------------------------------------------------------
    # 4. APPLICATION INTELLIGENCE STATUS QUERIES
    # ----------------------------------------------------------

    @patch("screen_vision.get_active_application_info", return_value=("Visual Studio Code", "code.exe"))
    def test_06_active_application_status_query(self, mock_info):
        print("\nTEST 6: Application Status Query — 'What application am I using?'")
        resp = commands.execute("what application am I using")
        self.assertIn("Visual Studio Code", resp)
        self.assertIn("code.exe", resp)

        resp2 = commands.execute("what is currently open")
        self.assertIn("Visual Studio Code", resp2)
        print(f"-> PASSED (Status query response: '{resp}')")

    # ----------------------------------------------------------
    # 5. APPLICATION SWITCHING
    # ----------------------------------------------------------

    @patch("commands.open_app", return_value="Opening spotify.")
    def test_07_application_switching(self, mock_open):
        print("\nTEST 7: Application Switching — 'Switch to Spotify'")
        resp = commands.execute("switch to Spotify")
        self.assertTrue(mock_open.called)
        self.assertEqual(resp, "Opening spotify.")
        self.assertEqual(session.last_action_detail.get("app"), "spotify")
        print(f"-> PASSED (Switched application: '{resp}')")

    # ----------------------------------------------------------
    # 6. NON-PERSISTENCE VERIFICATION
    # ----------------------------------------------------------

    def test_08_non_persistence_verification(self):
        print("\nTEST 8: Non-Persistence Check — Session Context never written to memory.json")
        mem = Memory()
        flat_data = mem.all()
        # Session context turns must not exist in permanent memory dictionary
        self.assertNotIn("turns", flat_data)
        self.assertNotIn("last_action", flat_data)
        print("-> PASSED (Session context remains strictly short-term in memory)")


if __name__ == "__main__":
    unittest.main()
