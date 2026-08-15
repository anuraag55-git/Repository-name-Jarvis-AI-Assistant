"""
session_context.py — Bounded Short-Term Conversation Context for Jarvis (Phase 3)

Tracks short-term conversation turns and recent actions in memory.
Enforces strict bounds:
    - MAX_TURNS = 12
    - CONTEXT_TTL = 120 (seconds) - Context auto-expires after 2 minutes of inactivity

CRITICAL SAFETY & PRIVACY RULES:
    - Short-term conversation history is NEVER written to memory.json
    - Context auto-clears on expiration
    - Ambiguous commands without valid active context require clarification
"""

import time
import re
from typing import Optional, Dict, Any


class SessionContext:
    MAX_TURNS = 12
    CONTEXT_TTL = 120  # seconds

    def __init__(self):
        self.turns = []
        self.last_action = None
        self.last_action_detail = {}
        self.last_action_timestamp = 0.0

    def record_user(self, message: str):
        self.turns.append({"role": "user", "content": message, "time": time.time()})
        self._trim()

    def record_assistant(self, message: str, action: Optional[str] = None, detail: Optional[Dict[str, Any]] = None):
        now = time.time()
        self.turns.append({"role": "assistant", "content": message, "time": now})
        if action:
            self.last_action = action
            self.last_action_detail = detail or {}
            self.last_action_timestamp = now
        self._trim()

    def is_expired(self) -> bool:
        """True if the short-term action context has passed the 120-second TTL."""
        if not self.last_action_timestamp:
            return True
        return (time.time() - self.last_action_timestamp) > self.CONTEXT_TTL

    def _trim(self):
        if len(self.turns) > self.MAX_TURNS:
            self.turns = self.turns[-self.MAX_TURNS:]

    def resolve_followup(self, command: str) -> Optional[str]:
        """
        Expand context-dependent follow-ups into explicit commands.
        Returns a rewritten command string or None if no rewrite applies.
        If context is expired or ambiguous, clears stale context and returns None or clarification signal.
        """
        cmd = command.lower().strip()

        # Check TTL Expiration
        if self.is_expired():
            self.last_action = None
            self.last_action_detail = {}
            self.last_action_timestamp = 0.0

        # Ambiguous pronoun/vague check without active context
        vague_commands = ("do it", "do that", "open it", "close it", "run it", "search it")
        if cmd in vague_commands and not self.last_action:
            return "CLARIFICATION_REQUIRED"

        if not self.last_action:
            return None

        # 1. VOLUME FOLLOW-UPS
        if self.last_action == "volume":
            from command_router import is_volume_increase, is_volume_decrease
            if is_volume_increase(cmd) or cmd in ("louder", "up", "make it louder", "turn it up"):
                return "increase volume"
            if is_volume_decrease(cmd) or cmd in ("quieter", "down", "make it quieter", "turn it down"):
                return "decrease volume"

        # 2. SPOTIFY FOLLOW-UPS
        if self.last_action == "spotify":
            if any(p in cmd for p in ("continue", "resume", "keep playing")):
                return "resume spotify"
            if cmd in ("pause it", "pause", "stop"):
                return "pause"
            if cmd.startswith("play ") or cmd in ("play music", "play my favorite song", "play a song"):
                song = cmd.replace("play", "", 1).strip()
                return f"play {song}" if song else "play music"

        # 3. APP OPEN FOLLOW-UPS (Spotify, Chrome, etc.)
        if self.last_action == "app_open":
            app = self.last_action_detail.get("app", "").lower()

            if app == "spotify":
                if cmd.startswith("play ") or cmd in ("play my favorite song", "play a song", "play music"):
                    song = cmd.replace("play", "", 1).strip()
                    return f"play {song}" if song else "play music"

            if app in ("chrome", "browser", "google chrome", "edge"):
                if cmd.startswith(("search for ", "search ", "look up ", "find ")):
                    query = re.sub(r"^(?:search\s+for|search|look\s+up|find)\s+", "", cmd).strip()
                    if query:
                        return f"search google for {query}"

            if cmd in ("close it", "close", f"close {app}"):
                return f"close {app}"

        return None

    def clear(self):
        """Clear all short-term context."""
        self.turns = []
        self.last_action = None
        self.last_action_detail = {}
        self.last_action_timestamp = 0.0

    def recent_summary(self, max_turns: int = 4) -> str:
        """Brief text summary for optional AI context injection."""
        recent = self.turns[-max_turns:]
        if not recent:
            return ""
        lines = []
        for turn in recent:
            role = "User" if turn["role"] == "user" else "Jarvis"
            lines.append(f"{role}: {turn['content']}")
        return "\n".join(lines)


# Module-level singleton used across Jarvis
session = SessionContext()
