import sys
import os
import time
import unittest
from unittest.mock import patch, MagicMock

import search_control
import ai_brain
import commands
import web_actions


class TestSearchAndInformation20(unittest.TestCase):

    def setUp(self):
        time.sleep(2.1)

    # ============================================================
    # DIRECT SEARCH MODULE TESTS
    # ============================================================

    def test_01_normal_web_search(self):
        print("\nTEST 1: Normal Web Search ('Python decorators')")
        results = search_control.search_web("Python decorators", max_results=3)
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        self.assertIn("title", results[0])
        self.assertIn("url", results[0])
        self.assertIn("snippet", results[0])
        self.assertIn("source", results[0])
        print(f"-> PASSED (Retrieved {len(results)} web results)")

    def test_02_news_search(self):
        print("\nTEST 2: News Search ('Nvidia')")
        results = search_control.get_news("Nvidia", max_results=3)
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        self.assertIn("title", results[0])
        self.assertIn("snippet", results[0])
        print(f"-> PASSED (Retrieved {len(results)} news results)")

    def test_03_search_context_formatting(self):
        print("\nTEST 3: Search Context Formatting")
        sample_results = [
            {"title": "Test Title", "url": "https://example.com", "snippet": "Test Snippet", "source": "example.com"}
        ]
        formatted = search_control.format_search_context(sample_results)
        self.assertIn("Test Title", formatted)
        self.assertIn("example.com", formatted)
        self.assertIn("Test Snippet", formatted)
        print("-> PASSED (Context string correctly formatted)")

    def test_04_no_results_and_error_handling(self):
        print("\nTEST 4: Empty Search & Error Handling")
        empty_res = search_control.search_web("", max_results=3)
        self.assertEqual(empty_res, [])
        ctx = search_control.format_search_context([])
        self.assertEqual(ctx, "No web search results available.")
        print("-> PASSED (Handled empty input & results gracefully)")

    # ============================================================
    # COMMAND ROUTING TESTS
    # ============================================================

    def test_05_browser_google_search_command(self):
        print("\nTEST 5: Command 'search Google for Python'")
        resp = commands.execute("search Google for Python")
        self.assertIn("Searching Google for python", resp)
        print(f"-> PASSED (Response: '{resp}')")

    def test_06_browser_youtube_search_command(self):
        print("\nTEST 6: Command 'search YouTube for Power BI'")
        resp = commands.execute("search YouTube for Power BI")
        self.assertIn("Searching YouTube for power bi", resp)
        print(f"-> PASSED (Response: '{resp}')")

    def test_07_general_ai_knowledge_command(self):
        print("\nTEST 7: Command 'what is Python?' (Static AI Knowledge)")
        resp = commands.execute("what is Python?")
        self.assertIsInstance(resp, str)
        self.assertGreater(len(resp), 5)
        print(f"-> PASSED (AI Response: '{resp[:80]}...')")

    def test_08_live_web_news_search_command(self):
        print("\nTEST 8: Command 'latest news about Nvidia' (Live News Search)")
        resp = commands.execute("latest news about Nvidia")
        self.assertIsInstance(resp, str)
        self.assertGreater(len(resp), 10)
        self.assertNotIn("I couldn't retrieve live information", resp)
        print(f"-> PASSED (Live Response: '{resp[:100]}...')")

    def test_09_live_web_search_command(self):
        print("\nTEST 9: Command 'tell me about GITAM University' (Live Web Search)")
        resp = commands.execute("tell me about GITAM University")
        self.assertIsInstance(resp, str)
        self.assertGreater(len(resp), 10)
        print(f"-> PASSED (Live Response: '{resp[:100]}...')")

    def test_10_what_happened_today_command(self):
        print("\nTEST 10: Command 'what happened today' (No Crash Test)")
        resp = commands.execute("what happened today")
        self.assertIsInstance(resp, str)
        print(f"-> PASSED (Response: '{resp[:80]}...')")

    # ============================================================
    # REGRESSION TESTS FOR EXISTING COMMANDS
    # ============================================================

    def test_11_open_website_regression(self):
        print("\nTEST 11: Regression - 'open youtube'")
        resp = commands.execute("open youtube")
        self.assertEqual(resp, "Opening youtube.")
        print("-> PASSED")

    def test_12_weather_regression(self):
        print("\nTEST 12: Regression - 'weather in Visakhapatnam'")
        resp = commands.execute("weather in Visakhapatnam")
        self.assertIn("weather is", resp.lower())
        print(f"-> PASSED (Weather output verified)")

    def test_13_time_date_timer_regression(self):
        print("\nTEST 13: Regression - Time & Date & Timer")
        time_resp = commands.execute("what time is it")
        date_resp = commands.execute("what is today's date")
        timer_resp = commands.execute("set a timer for 10 seconds")
        self.assertIn("The time is", time_resp)
        self.assertIn("Today is", date_resp)
        self.assertIn("Timer set for 10 seconds", timer_resp)
        print("-> PASSED")

    def test_14_memory_regression(self):
        print("\nTEST 14: Regression - Memory commands")
        rem_resp = commands.execute("remember my favorite color is blue")
        rec_resp = commands.execute("what is my favorite color")
        self.assertIn("favorite color", rem_resp)
        self.assertIn("blue", rec_resp.lower())
        print("-> PASSED")

    def test_15_system_info_regression(self):
        print("\nTEST 15: Regression - System info commands")
        bat_resp = commands.execute("battery level")
        cpu_resp = commands.execute("cpu usage")
        self.assertIsInstance(bat_resp, str)
        self.assertIn("cpu usage", cpu_resp.lower())
        print("-> PASSED")


if __name__ == "__main__":
    unittest.main()
