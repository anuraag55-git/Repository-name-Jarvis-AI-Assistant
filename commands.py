import os
import subprocess
import re
from datetime import datetime

from weather import get_weather
from timer_control import start_timer, cancel_timers
from memory import Memory
from ai_brain import fix_command, ask_ai, ask_ai_with_context, clear_conversation
from command_router import (
    normalize_command,
    should_use_ai_correction,
    is_memory_recall_query,
    is_live_search_query,
    is_volume_increase,
    is_volume_decrease,
    is_system_info_query,
)
from session_context import session
import search_control
import screen_control
import screen_ocr
import screen_vision
import computer_control
import task_execution
import task_agent



from app_launcher import open_app

from code_generator import generate_python

# ============================================================
# LIVE SEARCH HELPER
# ============================================================

def perform_live_search(query):
    """
    Perform live web/news search and summarize results via AI.
    Gracefully falls back to static AI brain or friendly error message if offline.
    """
    try:
        results, context = search_control.get_web_information(query)
        if results and context and context != "No web search results available.":
            return ask_ai_with_context(query, context)
        else:
            print("Live search returned no results, falling back to static AI brain.")
            return ask_ai(query)
    except Exception as e:
        print("Live Search Error:", e)
        return "I couldn't retrieve live information right now."


from web_actions import (
    open_website,
    google_search,
    youtube_search,
)
from reminder_control import is_reminder_command, process_reminder_command

import spotify_control

from volume_control import (
    increase_volume,
    decrease_volume,
    set_volume,
    mute,
    unmute,
)

from file_control import open_file
from system_control import (
    get_battery,
    get_cpu_usage,
    get_memory_usage,
    get_disk_usage,
    get_system_info,
    check_internet,
    lock_computer,
    request_shutdown,
    shutdown_computer,
    request_restart,
    restart_computer,
)

memory = Memory()

# ============================================================
# PENDING CONFIRMATION STATE
# ============================================================

pending_action = None  # Can be "shutdown" or "restart"

# ============================================================
# COORDINATE PARSER (for voice commands like "five hundred 300")
# ============================================================

_WORD_NUMBERS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000,
}


def _words_to_number(token):
    """
    Convert a word-number token or digit string to an integer.
    Returns None if conversion fails.
    Handles simple forms: "five", "five hundred", digit strings.
    """
    token = token.strip().lower()
    # Direct integer
    try:
        return int(token)
    except ValueError:
        pass

    # Single word
    if token in _WORD_NUMBERS:
        return _WORD_NUMBERS[token]

    # Multi-word: e.g. "five hundred"
    parts = token.split()
    result = 0
    current = 0
    for word in parts:
        if word not in _WORD_NUMBERS:
            return None
        val = _WORD_NUMBERS[word]
        if val == 100:
            current = (current if current else 1) * 100
        elif val == 1000:
            result += (current if current else 1) * 1000
            current = 0
        else:
            current += val
    return result + current


def _parse_coords(coords_str):
    """
    Parse a coordinate string into (x, y) integers.
    Accepts formats:
        "500 300"
        "500, 300"
        "500,300"
        "five hundred three hundred"
        "five hundred, three hundred"
    Returns (x, y) as ints or (None, None) if unparseable.
    """
    if not coords_str:
        return None, None

    # Normalise: replace commas/multiple spaces
    s = coords_str.replace(",", " ").strip()
    s = re.sub(r"\s+", " ", s)

    # Try splitting on " " into two numeric tokens
    parts = s.split(" ")

    # Strategy A: exactly two tokens (most common: "500 300")
    if len(parts) == 2:
        x = _words_to_number(parts[0])
        y = _words_to_number(parts[1])
        if x is not None and y is not None:
            return x, y

    # Strategy B: search from midpoint outward.
    # For "five hundred three hundred" (4 tokens), midpoint=2 gives
    # left="five hundred"=500, right="three hundred"=300 ✓
    mid = len(parts) // 2
    # Build search order: mid, mid-1, mid+1, mid-2, mid+2, ...
    indices = [mid]
    for offset in range(1, len(parts)):
        if mid - offset >= 1:
            indices.append(mid - offset)
        if mid + offset < len(parts):
            indices.append(mid + offset)

    for split_idx in indices:
        left = " ".join(parts[:split_idx])
        right = " ".join(parts[split_idx:])
        x = _words_to_number(left)
        y = _words_to_number(right)
        if x is not None and y is not None:
            return x, y

    return None, None



# ============================================================
# MAIN COMMAND HANDLER
# ============================================================


def execute(command):
    global pending_action

    command = command.lower().strip()
    command = normalize_command(command)

    followup = session.resolve_followup(command)
    if followup == "CLARIFICATION_REQUIRED":
        return "Could you please clarify which application or action you mean?"
    elif followup:
        command = followup

    session.record_user(command)

    # ============================================================
    # FILE NAME DETECTION
    # ============================================================

    filename_command = bool(
        re.search(
            r"^open\s+.+\.(jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4)$",
            command,
            re.IGNORECASE,
        )
    )

    extensionless_file_command = bool(
        re.search(
            r"^open\s+.+(jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4)$",
            command,
            re.IGNORECASE,
        )
    )

    # ============================================================
    # FILE NAME MATCH
    # ============================================================

    filename_match = re.match(
        r"^open\s+(.+?(?:jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4))$",
        command,
        re.IGNORECASE,
    )

    # ============================================================
    # AI COMMAND CORRECTION
    # ============================================================

    normalized_command = command

    if is_reminder_command(normalized_command):
        command = normalized_command
    elif filename_command or extensionless_file_command:
        command = normalized_command
    elif should_use_ai_correction(
        normalized_command,
        is_reminder=False,
        is_filename=False,
    ):
        print("Original :", command)
        command = fix_command(command)
        print("AI Corrected:", command)
        command = command.lower().strip()
        command = normalize_command(command)
    else:
        command = normalized_command

    print("Corrected:", command)

    # ============================================================
    # COMMAND DISPLAY
    # ============================================================

    print("=" * 60)
    print("COMMAND :", command)
    print("=" * 60)

    # ============================================================
    # COMPOSITE TASK EXECUTION (PHASE 2 WORKFLOWS)
    # ============================================================

    if task_execution.is_composite_task_command(command):
        print("COMPOSITE TASK AGENT EXECUTION REQUEST:", command)
        return task_agent.agent.run_task(command)

    # ============================================================
    # APPLICATION SWITCHING & ACTIVE WINDOW QUERIES (PHASE 3)
    # ============================================================

    elif command.startswith("switch to "):
        app_name = command[len("switch to "):].strip()
        if not app_name:
            return "Which application should I switch to?"
        print("SWITCH APP REQUEST:", app_name)
        resp = open_app(app_name)
        session.record_assistant(resp, action="app_open", detail={"app": app_name})
        return resp

    elif command in [
        "what application am i using",
        "what app am i using",
        "what application is open",
        "what app is open",
        "what is currently open",
        "what window is active",
        "which window is active",
        "active window",
    ]:
        title, app = screen_vision.get_active_application_info()
        return f"You are currently using {title} ({app})."

    # ============================================================
    # GREETINGS
    # ============================================================

    if command in [
        "hello",
        "hi",
        "hey",
        "hey jarvis",
    ]:
        return "Hello. How can I help you?"

    # ============================================================
    # THANKS
    # ============================================================

    elif command in [
        "thanks",
        "thank you",
        "thankyou",
    ]:
        return "You're welcome."

    # ============================================================
    # REMINDERS
    # ============================================================

    elif is_reminder_command(command):
        return process_reminder_command(command)

    # ============================================================
    # TIME
    # ============================================================

    elif (
        command == "time"
        or command == "what time is it"
        or command == "what is the time"
        or command == "tell me the time"
        or command == "current time"
    ):
        current_time = datetime.now().strftime("%I:%M %p")
        return f"The time is {current_time}."

    # ============================================================
    # TIMERS
    # ============================================================

    elif (
        "set a timer" in command
        or "set timer" in command
        or "start a timer" in command
        or "start timer" in command
        or command.startswith("timer ")
    ):
        timer_command = command
        timer_match = re.search(
            r"(\d+(?:\.\d+)?)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)",
            timer_command,
            re.IGNORECASE,
        )

        if not timer_match:
            return "Tell me the duration, for example, 5 minutes."

        value = float(timer_match.group(1))
        unit = timer_match.group(2).lower()

        if unit.startswith("second") or unit.startswith("sec"):
            seconds = value
        elif unit.startswith("minute") or unit.startswith("min"):
            seconds = value * 60
        elif unit.startswith("hour") or unit.startswith("hr"):
            seconds = value * 3600
        else:
            return "I couldn't understand the timer duration."

        return start_timer(seconds, "Jarvis timer")

    # ============================================================
    # DATE
    # ============================================================

    elif (
        command == "date"
        or "what is today's date" in command
        or "what date is it" in command
    ):
        current_date = datetime.now().strftime("%B %d, %Y")
        return f"Today is {current_date}."

    # ============================================================
    # WEATHER
    # ============================================================

    elif (
        "weather" in command
        or "temperature" in command
        or "will it rain" in command
    ):
        city = ""

        if " in " in command:
            city = command.split(" in ", 1)[1].strip()
        elif " at " in command:
            city = command.split(" at ", 1)[1].strip()

        if not city:
            city = "Visakhapatnam"

        print("WEATHER REQUEST:", city)
        return get_weather(city)

    # ============================================================
    # SYSTEM INFORMATION
    # ============================================================

    elif any(word in command for word in [
        "battery level",
        "battery",
        "check battery",
        "how much battery",
    ]):
        return get_battery()

    elif any(word in command for word in [
        "cpu usage",
        "cpu",
        "processor usage",
        "processor",
        "how much cpu",
    ]):
        return get_cpu_usage()

    elif any(word in command for word in [
        "ram",
        "memory",
        "ram usage",
        "memory usage",
        "how much memory",
        "how much ram",
    ]):
        return get_memory_usage()

    elif any(word in command for word in [
        "disk space",
        "storage",
        "disk",
        "free space",
        "free disk",
        "how much disk",
        "how much storage",
    ]):
        return get_disk_usage()

    elif any(word in command for word in [
        "system information",
        "system info",
        "computer information",
        "about my computer",
        "tell me about my computer",
    ]):
        return get_system_info()

    elif any(word in command for word in [
        "internet",
        "internet connection",
        "internet working",
        "am i connected",
        "connected to internet",
    ]):
        return check_internet()

    # ============================================================
    # SYSTEM CONTROLS
    # ============================================================

    elif (
        "lock computer" in command
        or "lock my computer" in command
        or "lock the computer" in command
        or command == "lock"
    ):
        return lock_computer()

    elif (
        ("shutdown" in command
        or "shut down" in command
        or "power off" in command)
        and not command.startswith("type ")
    ):
        if pending_action == "shutdown":
            # User is confirming shutdown
            if any(word in command for word in ["yes", "confirm", "do it", "okay", "ok", "sure"]):
                pending_action = None
                return shutdown_computer()
            elif any(word in command for word in ["no", "cancel", "don't", "dont", "stop"]):
                pending_action = None
                return "Cancelled shutdown."
            else:
                # Still waiting for confirmation
                return request_shutdown()
        else:
            # New shutdown request - ask for confirmation
            pending_action = "shutdown"
            return request_shutdown()

    elif (
        ("restart" in command
        or "reboot" in command)
        and not command.startswith("type ")
    ):
        if pending_action == "restart":
            # User is confirming restart
            if any(word in command for word in ["yes", "confirm", "do it", "okay", "ok", "sure"]):
                pending_action = None
                return restart_computer()
            elif any(word in command for word in ["no", "cancel", "don't", "dont", "stop"]):
                pending_action = None
                return "Cancelled restart."
            else:
                # Still waiting for confirmation
                return request_restart()
        else:
            # New restart request - ask for confirmation
            pending_action = "restart"
            return request_restart()

    # ============================================================
    # MEMORY - CLEAR CONFIRMATION
    # ============================================================

    elif command in ["clear my memories", "clear all my memories", "delete all memories", "forget everything"]:
        if memory.has_pending_clear():
            # User is confirming clear
            if any(word in command for word in ["yes", "confirm", "do it", "okay", "ok", "sure"]):
                memory.confirm_clear()
                return "All memories have been cleared."
            elif any(word in command for word in ["no", "cancel", "don't", "dont", "stop"]):
                memory.cancel_clear()
                return "Cancelled."
            else:
                # Still waiting
                return memory.request_clear_confirmation()
        else:
            # New clear request - ask for confirmation
            return memory.request_clear_confirmation()

    elif command in ["yes", "confirm", "do it", "okay", "ok", "sure"]:
        if memory.has_pending_clear():
            memory.confirm_clear()
            return "All memories have been cleared."
        # Fall through if not clearing

    elif command in ["no", "cancel", "don't", "dont", "stop"]:
        if memory.has_pending_clear():
            memory.cancel_clear()
            return "Cancelled."
        # Fall through if not clearing

    # ============================================================
    # MEMORY - FORGET INDIVIDUAL MEMORIES
    # ============================================================

    elif any(word in command for word in [
        "forget my",
        "forget that i",
        "delete my",
        "delete the memory",
        "forget the memory",
        "forget about my"
    ]):
        # Extract what to forget
        text = command
        for prefix in ["forget my", "forget that i", "delete my", "delete the memory", "forget the memory", "forget about my"]:
            if text.startswith(prefix):
                text = text.replace(prefix, "", 1).strip()
                break
        
        text = text.replace("?", "").strip()
        
        if text:
            # Try to forget the memory
            forgotten = memory.forget_memory(text)
            if forgotten:
                return f"I've forgotten your {text}."
            else:
                return f"I don't have that memory."
        
        return "What should I forget?"

    # ============================================================
    # MEMORY - LIST ALL MEMORIES
    # ============================================================

    elif any(word in command for word in [
        "what do you remember about me",
        "tell me what you remember",
        "list my memories",
        "list all my memories",
        "what do you know about me",
        "tell me everything you remember",
        "show my memories"
    ]):
        summary = memory.get_memory_summary()
        return summary

    # ============================================================
    # MEMORY - REMEMBER (EXISTING)
    # ============================================================

    elif command.startswith("remember"):
        text = command.replace("remember", "", 1).strip()

        if " is " in text:
            key, value = text.split(" is ", 1)
            key = key.strip()
            value = value.strip()

            memory.store_memory(key, value)
            return f"I'll remember that {key} is {value}."

        if text:
            # Generic remember without "is"
            memory.store_memory("note", text)
            return "I'll remember that."

        return "What should I remember?"

    elif command.startswith("my ") and " is " in command:
        key, value = command.split(" is ", 1)
        key = key.replace("my", "").strip()
        value = value.strip()

        memory.store_memory(key, value)
        return f"I'll remember your {key}."

    elif command.startswith("i am ") or command.startswith("i'm "):
        if command.startswith("i am "):
            value = command.replace("i am", "").strip()
        else:
            value = command.replace("i'm", "").strip()

        memory.store_memory("identity", value)
        return "Got it."

    elif command.startswith("i study"):
        value = command.replace("i study", "").strip()
        memory.store_memory("study", value)
        return "I'll remember that."

    # ============================================================
    # MEMORY - RECALL
    # ============================================================

    elif is_memory_recall_query(command):

        # Extract the key
        key = (
            command
            .replace("what is my", "")
            .replace("tell me my", "")
            .replace("do you remember my", "")
            .replace("do you know my", "")
            .replace("what's my", "")
            .replace("whats my", "")
            .replace("?", "")
            .strip()
        )

        if key:
            memory_obj = memory.recall_memory(key)
            if memory_obj:
                value = memory_obj.get("value")
                return f"Your {key} is {value}."
            else:
                value = memory.recall(key)
                if value:
                    return f"Your {key} is {value}."
        
        return "I don't remember that yet."

    elif any(pattern in command for pattern in [
        "do i ",
        "did i ",
        "do you remember that i",
        "do you remember that i use",
        "do you remember that i have",
        "do you remember that i like",
        "do you remember that i am",
    ]) and not is_system_info_query(command):
        # Questions like "Do I use VS Code?" or "Do you remember that I use Python?"
        text = command.replace("do you remember that ", "").replace("?", "").strip()
        
        # Search for this information
        found = False
        for prefix in ["do i ", "did i "]:
            if command.startswith(prefix):
                search_term = command.replace(prefix, "").replace("?", "").strip()
                results = memory.search_memory(search_term)
                if results:
                    for result in results:
                        return f"Yes, {result.get('key')} is {result.get('value')}."
                found = True
                break
        
        if not found:
            return "I don't remember that."
        return "I don't remember that."

    # ============================================================
    # AI PROJECT GENERATOR
    # ============================================================

    elif (
        command.startswith("build ")
        or command.startswith("create project ")
        or command.startswith("make project ")
    ):
        if command.startswith("build "):
            project = command.replace("build", "").strip()
        elif command.startswith("create project "):
            project = command.replace("create project", "").strip()
        else:
            project = command.replace("make project", "").strip()

        if not project:
            return "Tell me what project you want me to build."

        path = generate_python(project)

        if not path:
            return "I couldn't generate the project."

        try:
            subprocess.Popen(["code", path])
        except Exception:
            pass

        return f"I built {project} and opened it in Visual Studio Code."

    # ============================================================
    # SCREEN CONTROL
    # ============================================================

    elif (
        command in [
            "what is my screen resolution",
            "what is my screen resolution?",
            "what is my display resolution",
            "what is my display resolution?",
            "screen resolution",
            "display resolution",
        ]
        or "screen resolution" in command
        or "display resolution" in command
    ):
        width, height = screen_control.get_screen_size()
        if width > 0 and height > 0:
            return f"Your screen resolution is {width} by {height}."
        return "I couldn't detect your screen resolution."

    elif command in [
        "take a screenshot",
        "save a screenshot",
        "take a screen shot",
        "save screenshot",
        "take screenshot",
        "save the screenshot",
    ] or (
        ("take" in command or "save" in command)
        and ("screenshot" in command or "screen shot" in command)
    ):
        print("SCREENSHOT SAVE REQUEST:", command)
        return screen_control.save_screenshot()

    elif (
        "capture active window" in command
        or "capture the active window" in command
        or "capture current window" in command
        or "capture the current window" in command
        or "active window capture" in command
    ):
        print("ACTIVE WINDOW CAPTURE REQUEST:", command)
        img, title = screen_control.capture_active_window()
        if img:
            return f"Captured {title}."
        return "Unable to capture the active window."

    elif (
        "capture my screen" in command
        or "capture the screen" in command
        or "capture screen" in command
    ):
        print("SCREEN CAPTURE REQUEST:", command)
        img = screen_control.capture_screen()
        if img:
            return "Screen captured."
        return "Unable to capture screen."

    # ============================================================
    # SCREEN OCR & TEXT READING
    # ============================================================

    elif (
        "what does this error say" in command
        or "what error is" in command
        or "read the error" in command
        or "what does the error say" in command
    ):
        print("SCREEN OCR ERROR QUERY:", command)
        text = screen_ocr.extract_text_from_screen()
        return screen_ocr.summarize_ocr_text(text, error_mode=True)

    elif (
        "read active window" in command
        or "read the active window" in command
        or "read current window" in command
        or "read the current window" in command
    ):
        print("ACTIVE WINDOW OCR REQUEST:", command)
        text, title = screen_ocr.extract_text_from_active_window()
        return screen_ocr.summarize_ocr_text(text, window_title=title)

    elif (
        command in [
            "read my screen",
            "read the text on my screen",
            "what text is on my screen",
            "what text is visible",
            "what text is visible on my screen",
            "what does my screen say",
            "read this screen",
            "read this page",
            "read screen",
        ]
        or "read my screen" in command
        or "read the text on my screen" in command
        or "what text is on my screen" in command
        or "what does my screen say" in command
        or "read this screen" in command
        or "read this page" in command
    ):
        print("SCREEN OCR READ REQUEST:", command)
        text = screen_ocr.extract_text_from_screen()
        return screen_ocr.summarize_ocr_text(text)

    # ============================================================
    # SCREEN RECOGNITION 2.0 (AI VISUAL REASONING)
    # ============================================================

    elif (
        command in [
            "what is on my screen",
            "what's on my screen",
            "describe my screen",
            "summarize my screen",
            "summarize the screen",
            "what application am i using",
            "what app am i using",
            "what application is open",
            "what app is open",
            "what does this error mean",
            "explain this error",
            "what is happening on my screen",
            "what am i looking at",
            "what buttons are visible",
            "analyze my screen",
            "explain my screen",
        ]
        or "what is on my screen" in command
        or "what's on my screen" in command
        or "describe my screen" in command
        or "summarize my screen" in command
        or "what application am i using" in command
        or "what app am i using" in command
        or "what app is open" in command
        or "what application is open" in command
        or "what does this error mean" in command
        or "explain this error" in command
        or "what is happening on my screen" in command
        or "what am i looking at" in command
        or "what buttons are visible" in command
        or "analyze my screen" in command
    ):
        print("SCREEN VISION REASONING REQUEST:", command)
        return screen_vision.analyze_screen(command)

    # ============================================================
    # COMPUTER CONTROL 1.0 — USER-DIRECTED INPUT
    # ============================================================

    elif (
        command.startswith("move mouse to ")
        or command.startswith("move the mouse to ")
        or command.startswith("move cursor to ")
        or command.startswith("move the cursor to ")
    ):
        print("COMPUTER CONTROL — MOVE MOUSE:", command)
        coords_str = (
            command
            .replace("move the mouse to", "")
            .replace("move mouse to", "")
            .replace("move the cursor to", "")
            .replace("move cursor to", "")
            .strip()
        )
        x, y = _parse_coords(coords_str)
        if x is None:
            return "I couldn't determine the mouse coordinates."
        return computer_control.move_mouse(x, y)

    elif (
        command.startswith("click at ")
        or command.startswith("left click at ")
        or command.startswith("click on ")
    ):
        print("COMPUTER CONTROL — CLICK:", command)
        coords_str = (
            command
            .replace("left click at", "")
            .replace("click at", "")
            .replace("click on", "")
            .strip()
        )
        x, y = _parse_coords(coords_str)
        if x is None:
            return "I couldn't determine the click coordinates."
        return computer_control.click(x, y)

    elif (
        command.startswith("double click at ")
        or command.startswith("double-click at ")
        or command.startswith("double click on ")
    ):
        print("COMPUTER CONTROL — DOUBLE CLICK:", command)
        coords_str = (
            command
            .replace("double-click at", "")
            .replace("double click at", "")
            .replace("double click on", "")
            .strip()
        )
        x, y = _parse_coords(coords_str)
        if x is None:
            return "I couldn't determine the double-click coordinates."
        return computer_control.double_click(x, y)

    elif (
        command.startswith("right click at ")
        or command.startswith("right-click at ")
        or command.startswith("right click on ")
    ):
        print("COMPUTER CONTROL — RIGHT CLICK:", command)
        coords_str = (
            command
            .replace("right-click at", "")
            .replace("right click at", "")
            .replace("right click on", "")
            .strip()
        )
        x, y = _parse_coords(coords_str)
        if x is None:
            return "I couldn't determine the right-click coordinates."
        return computer_control.right_click(x, y)

    elif command in ("scroll up", "scroll down"):
        print("COMPUTER CONTROL — SCROLL:", command)
        direction = "up" if "up" in command else "down"
        return computer_control.scroll(direction)

    elif (
        command.startswith("press ")
        and not command.startswith("press play")
        and not command.startswith("press pause")
    ):
        print("COMPUTER CONTROL — KEYBOARD:", command)
        keys_str = command[len("press "):].strip()
        parts = keys_str.split()
        if len(parts) == 1:
            return computer_control.press_key(parts[0])
        else:
            return computer_control.hotkey(*parts)

    elif (
        command.startswith("type ")
        and not command.startswith("type of")
    ):
        print("COMPUTER CONTROL — TYPE:", command)
        # Strip optional surrounding quotes
        text = command[len("type "):].strip().strip("'\"")
        if not text:
            return "What should I type?"
        return computer_control.type_text(text)

    # ============================================================
    # BROWSER SEARCH & NAVIGATION
    # ============================================================


    elif (
        command.startswith("search google for ")
        or command.startswith("search on google for ")
        or command.startswith("google search ")
        or command == "search google for"
    ):
        query = (
            command
            .replace("search google for", "", 1)
            .replace("search on google for", "", 1)
            .replace("google search", "", 1)
            .strip()
        )
        if not query:
            return "What should I search for on Google?"
        return google_search(query)

    elif (
        command.startswith("search youtube for ")
        or command.startswith("youtube search ")
        or command == "search youtube for"
    ):
        query = (
            command
            .replace("search youtube for", "", 1)
            .replace("youtube search", "", 1)
            .strip()
        )
        if not query:
            return "What should I search for on YouTube?"
        return youtube_search(query)

    # ============================================================
    # LIVE WEB SEARCH & NEWS (INFORMATION RETRIEVAL)
    # ============================================================

    elif is_live_search_query(command):
        print("LIVE SEARCH REQUEST:", command)
        return perform_live_search(command)

    # ============================================================
    # AI BRAIN (reasoning / general knowledge only)
    # ============================================================

    elif any(word in command for word in [
        "explain",
        "who is",
        "what is",
        "where is",
        "when did",
        "why",
        "how",
        "solve",
        "calculate",
        "write",
        "generate",
        "difference",
        "compare",
        "essay",
        "python",
        "code",
        "program",
        "question",
        "meaning",
    ]) and not is_system_info_query(command) and not is_memory_recall_query(command):
        return ask_ai(command)

    # ============================================================
    # SPOTIFY
    # ============================================================

    elif (
        "next song" in command
        or command == "next"
        or "skip" in command
    ):
        return spotify_control.next_song()

    elif (
        "previous song" in command
        or command == "previous"
        or "back" in command
    ):
        return spotify_control.previous_song()

    elif "pause" in command:
        return spotify_control.pause()

    # ============================================================
    # SPOTIFY RESUME
    # ============================================================

    elif (
        (
            "resume" in command
            or "continue" in command
        )
        and (
            "spotify" in command
            or "song" in command
            or command in ["resume", "continue"]
        )
    ):
        return spotify_control.resume()

    elif command.startswith("play"):
        song = command.replace("play", "", 1).strip()

        if song:
            return spotify_control.play_song(song)

        return "Which song should I play?"

    # ============================================================
    # VOLUME CONTROL
    # ============================================================

    elif (
        "set volume" in command
        or "volume to" in command
        or "volume at" in command
    ):
        volume_match = re.search(
            r"(\d{1,3})\s*(?:%|percent)?",
            command,
        )

        if not volume_match:
            return "Tell me the volume level, for example, 40 percent."

        level = int(volume_match.group(1))

        if level > 100:
            level = 100

        resp = set_volume(level)
        session.record_assistant(resp, action="volume", detail={"level": level})
        return resp

    elif (
        is_volume_increase(command)
        or "increase volume" in command
        or "increase the volume" in command
        or "turn up volume" in command
        or "turn up the volume" in command
        or command == "volume up"
    ):
        resp = increase_volume()
        session.record_assistant(resp, action="volume")
        return resp

    elif (
        is_volume_decrease(command)
        or "decrease volume" in command
        or "decrease the volume" in command
        or "turn down volume" in command
        or "turn down the volume" in command
        or command == "volume down"
    ):
        resp = decrease_volume()
        session.record_assistant(resp, action="volume")
        return resp

    # ============================================================
    # MUTE
    # ============================================================

    elif (
        command == "mute"
        or command == "mute volume"
        or command == "mute the volume"
    ):
        return mute()

    # ============================================================
    # UNMUTE
    # ============================================================

    elif (
        command == "unmute"
        or command == "unmute volume"
        or command == "unmute the volume"
    ):
        return unmute()

    # ============================================================
    # FILES AND FOLDERS
    # ============================================================

    elif (
        command.startswith("open folder")
        or command.startswith("open file")
        or command.startswith("open downloads")
        or command.startswith("open download")
        or command.startswith("open desktop")
        or command.startswith("open documents")
        or command.startswith("open document")
        or command.startswith("open pictures")
        or command.startswith("open picture")
        or command.startswith("open music")
        or command.startswith("open videos")
        or command.startswith("open video")
        or command.startswith("open resume")
        or re.search(
            r"^open\s+.+(jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4)$",
            command,
            re.IGNORECASE,
        )
    ):
        filename_match = re.match(
            r"^open\s+(.+?(?:jpg|jpeg|png|gif|pdf|doc|docx|xls|xlsx|ppt|pptx|txt|py|mp3|mp4))$",
            command,
            re.IGNORECASE,
        )

        if filename_match:
            filename = filename_match.group(1).strip()
            print("FILE REQUEST:", filename)
            return open_file(filename)

        name = command
        name = name.replace("open folder", "", 1)
        name = name.replace("open file", "", 1)
        name = name.replace("open downloads folder", "downloads", 1)
        name = name.replace("open download folder", "downloads", 1)
        name = name.replace("open downloads", "downloads", 1)
        name = name.replace("open download", "downloads", 1)
        name = name.replace("open desktop", "desktop", 1)
        name = name.replace("open documents", "documents", 1)
        name = name.replace("open document", "documents", 1)
        name = name.replace("open pictures", "pictures", 1)
        name = name.replace("open picture", "pictures", 1)
        name = name.replace("open music", "music", 1)
        name = name.replace("open videos", "videos", 1)
        name = name.replace("open video", "videos", 1)
        name = name.replace("open", "", 1).strip()

        if name:
            return open_file(name)

        return "Which file or folder should I open?"

    # ============================================================
    # WEBSITES
    # ============================================================

    elif command.startswith("open youtube"):
        print("WEBSITE REQUEST: youtube")
        return open_website("youtube")

    elif command.startswith("open google"):
        print("WEBSITE REQUEST: google")
        return open_website("google")

    elif command.startswith("open gmail"):
        print("WEBSITE REQUEST: gmail")
        return open_website("gmail")

    elif command.startswith("open chatgpt"):
        print("WEBSITE REQUEST: chatgpt")
        return open_website("chatgpt")


    # ============================================================
    # APPLICATIONS
    # ============================================================

    elif command.startswith("open"):
        app_name = command.replace("open", "", 1).strip()

        if not app_name:
            return "Which application should I open?"

        print("APP REQUEST:", app_name)
        resp = open_app(app_name)
        session.record_assistant(resp, action="app_open", detail={"app": app_name})
        return resp


    # ============================================================
    # SYSTEM (existing section below - preserved for backward compatibility)
    # ============================================================

    # ============================================================
    # EXIT
    # ============================================================

    elif command in [
        "exit",
        "quit",
        "bye",
        "goodbye",
        "thanks",
        "thank you",
    ]:
        clear_conversation()
        return "exit"

    # ============================================================
    # UNKNOWN
    # ============================================================

    else:
        return ask_ai(command)
