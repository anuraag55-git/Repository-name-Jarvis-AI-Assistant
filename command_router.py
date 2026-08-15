"""
command_router.py — Deterministic command classification for Jarvis.

Separates locally-handled commands from AI-dependent ones so simple
voice commands are not sent to the LLM or corrupted by AI correction.
"""

import re

# Commands that must never pass through AI speech correction
EXACT_COMMANDS = frozenset([
    "open youtube", "open google", "open gmail", "open chatgpt", "open spotify",
    "exit", "quit", "bye", "goodbye", "thanks", "thank you", "thankyou",
    "hello", "hi", "hey", "hey jarvis",
    "mute", "mute volume", "mute the volume",
    "unmute", "unmute volume", "unmute the volume",
    "volume up", "volume down",
    "scroll up", "scroll down",
    "next", "previous", "resume", "continue",
    "lock", "lock computer", "lock my computer", "lock the computer",
])

# Substrings that indicate a system-info query (not user memory recall)
SYSTEM_INFO_MARKERS = [
    "battery", "cpu", "processor", "ram usage", "memory usage",
    "how much ram", "how much memory", "disk space", "free space",
    "free disk", "how much disk", "how much storage", "storage",
    "system information", "system info", "computer information",
    "about my computer", "tell me about my computer",
    "internet connection", "internet working", "connected to internet",
    "am i connected", "screen resolution", "display resolution",
    "screen size", "display size",
]

# Live-search triggers that must not capture local system queries
LIVE_SEARCH_PREFIXES = (
    "latest news", "news about", "news on",
    "what is the latest news", "what's the latest news",
    "what's the latest on", "what is the latest on",
    "what's happening with", "what happened today with",
    "what happened today in", "what happened in ", "what happened today",
    "current price of", "current info about", "current information about",
    "tell me about", "tell me regarding",
    "search for ", "search the web for ", "look up ",
    "find information about ", "find info about ",
)

MEMORY_RECALL_PREFIXES = (
    "what is my", "tell me my", "do you remember my",
    "do you know my", "what's my", "whats my",
)


def normalize_command(command: str) -> str:
    """Normalize phrasing variants without changing intent."""
    cmd = command.lower().strip()
    cmd = cmd.replace("jarvis", "").strip()
    cmd = re.sub(r"\s+", " ", cmd)

    # launch/start → open (apps)
    for prefix in ("launch ", "start "):
        if cmd.startswith(prefix):
            rest = cmd[len(prefix):].strip()
            if rest and not rest.startswith(("a timer", "timer ")):
                cmd = f"open {rest}"
            break

    return cmd


def is_system_info_query(command: str) -> bool:
    """True when the user is asking about the computer, not stored memories."""
    cmd = command.lower()
    return any(marker in cmd for marker in SYSTEM_INFO_MARKERS)


def is_memory_recall_query(command: str) -> bool:
    """True for personal-memory recall, excluding system-info queries."""
    cmd = command.lower().strip().rstrip("?")
    if is_system_info_query(cmd):
        return False
    return any(cmd.startswith(p) for p in MEMORY_RECALL_PREFIXES)


def is_live_search_query(command: str) -> bool:
    """True for web/news search; excludes local system queries."""
    cmd = command.lower().strip()
    if is_system_info_query(cmd):
        return False
    if "my computer" in cmd or "my pc" in cmd or "my system" in cmd:
        return False
    return any(
        cmd.startswith(p) or p in cmd
        for p in LIVE_SEARCH_PREFIXES
    )


def is_volume_increase(command: str) -> bool:
    cmd = command.lower()
    return any(p in cmd for p in (
        "increase volume", "increase the volume",
        "turn up volume", "turn up the volume",
        "turn the volume up", "volume up",
        "make it louder", "make louder",
    ))


def is_volume_decrease(command: str) -> bool:
    cmd = command.lower()
    return any(p in cmd for p in (
        "decrease volume", "decrease the volume",
        "turn down volume", "turn down the volume",
        "turn the volume down", "volume down",
        "make it quieter", "make quieter",
    ))


def is_volume_set(command: str) -> bool:
    cmd = command.lower()
    return "set volume" in cmd or "volume to" in cmd or "volume at" in cmd


def is_volume_command(command: str) -> bool:
    cmd = command.lower().strip()
    if cmd in ("mute", "mute volume", "mute the volume", "unmute",
               "unmute volume", "unmute the volume"):
        return True
    return is_volume_increase(cmd) or is_volume_decrease(cmd) or is_volume_set(cmd)


def is_spotify_transport(command: str) -> bool:
    """Spotify playback controls (not 'play <song>')."""
    cmd = command.lower().strip()
    if any(p in cmd for p in ("next song", "previous song", "skip")):
        return True
    if cmd in ("next", "previous", "pause"):
        return True
    if "pause" in cmd and "timer" not in cmd:
        return True
    if ("resume" in cmd or "continue" in cmd) and (
        "spotify" in cmd or "song" in cmd or "music" in cmd
        or cmd in ("resume", "continue", "continue playing", "continue the song")
    ):
        return True
    return False


def is_spotify_play_song(command: str) -> bool:
    cmd = command.lower().strip()
    return cmd.startswith("play ") and cmd not in ("play", "play music")


def is_app_open_command(command: str) -> bool:
    cmd = command.lower().strip()
    return cmd.startswith("open ") and not any(
        cmd.startswith(p) for p in (
            "open folder", "open file", "open youtube", "open google",
            "open gmail", "open chatgpt", "open downloads", "open download",
            "open desktop", "open documents", "open document",
            "open pictures", "open picture", "open music", "open videos",
            "open video", "open resume",
        )
    )


def is_ai_knowledge_query(command: str) -> bool:
    """Reasoning / general-knowledge queries suited for the LLM."""
    cmd = command.lower()
    ai_triggers = (
        "explain", "who is", "what is", "where is", "when did",
        "why", "how", "solve", "calculate", "write", "generate",
        "difference", "compare", "essay", "python", "code",
        "program", "question", "meaning",
    )
    if is_system_info_query(cmd) or is_memory_recall_query(cmd):
        return False
    return any(t in cmd for t in ai_triggers)


def should_use_ai_correction(
    command: str,
    *,
    is_reminder: bool = False,
    is_filename: bool = False,
) -> bool:
    """
    Only run speech-to-text correction when the command likely contains
    misheard app/song/website names — never for deterministic handlers.
    """
    if is_reminder or is_filename:
        return False

    cmd = command.lower().strip()

    if cmd in EXACT_COMMANDS:
        return False

    if is_volume_command(cmd) or is_spotify_transport(cmd):
        return False

    if is_system_info_query(cmd):
        return False

    if cmd.startswith(("open youtube", "open google", "open gmail", "open chatgpt", "open spotify")):
        return False

    if cmd.startswith(("search google for ", "search on google for ", "google search ",
                       "search youtube for ", "youtube search ")):
        return False

    # Correct likely STT errors in media / navigation commands
    correction_triggers = ("play", "open", "search", "youtube", "spotify", "google")
    return any(word in cmd for word in correction_triggers)


def classify(command: str) -> str:
    """Return a coarse route label for logging and tests."""
    cmd = normalize_command(command)
    if is_volume_command(cmd):
        return "volume"
    if is_spotify_transport(cmd):
        return "spotify_transport"
    if is_spotify_play_song(cmd):
        return "spotify_play"
    if cmd.startswith("open spotify") or cmd == "open spotify":
        return "app_open"
    if is_system_info_query(cmd):
        return "system_info"
    if is_memory_recall_query(cmd):
        return "memory_recall"
    if is_live_search_query(cmd):
        return "live_search"
    if is_ai_knowledge_query(cmd):
        return "ai_knowledge"
    if cmd.startswith("open"):
        return "app_open"
    return "unknown"
