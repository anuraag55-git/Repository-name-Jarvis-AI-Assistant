import json
import os
import re
import threading
import time
import winsound
from datetime import datetime, timedelta


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
REMINDERS_FILE = os.path.join(DATA_DIR, "reminders.json")
_active_reminders = {}


def _ensure_storage():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(REMINDERS_FILE):
        with open(REMINDERS_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)


def _read_store():
    _ensure_storage()

    try:
        with open(REMINDERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        if isinstance(data, list):
            return data
        return []
    except (json.JSONDecodeError, OSError):
        return []


def _write_store(reminders):
    _ensure_storage()

    try:
        with open(REMINDERS_FILE, "w", encoding="utf-8") as file:
            json.dump(reminders, file, indent=4)
    except OSError:
        pass


def _normalize_message(text):
    if not text:
        return "Reminder"

    cleaned = text.strip().strip(".?!,;:")
    return cleaned if cleaned else "Reminder"


def _next_id():
    reminder_list = _read_store()
    highest = 0

    for item in reminder_list:
        try:
            reminder_id = int(item.get("id", 0))
            highest = max(highest, reminder_id)
        except (TypeError, ValueError):
            continue

    return highest + 1


def _build_reminder(message, trigger_at):
    return {
        "id": _next_id(),
        "message": _normalize_message(message),
        "trigger_at": trigger_at.isoformat(),
        "status": "pending",
        "created_at": datetime.now().isoformat(),
    }


def _schedule_reminder(reminder):
    reminder_id = int(reminder["id"])
    trigger_at = datetime.fromisoformat(reminder["trigger_at"])
    remaining = (trigger_at - datetime.now()).total_seconds()

    if remaining <= 0:
        _trigger_reminder(reminder)
        return

    timer = threading.Timer(remaining, _trigger_reminder, args=(reminder,))
    timer.daemon = True
    _active_reminders[reminder_id] = timer
    timer.start()


def _save_reminder(reminder):
    reminder_list = _read_store()
    reminder_list.append(reminder)
    _write_store(reminder_list)


def _update_status(reminder_id, new_status):
    reminder_list = _read_store()
    changed = False

    for reminder in reminder_list:
        if int(reminder.get("id", -1)) == int(reminder_id):
            reminder["status"] = new_status
            changed = True

    if changed:
        _write_store(reminder_list)


def _trigger_reminder(reminder):
    reminder_id = int(reminder["id"])
    message = reminder.get("message", "Reminder")

    _update_status(reminder_id, "triggered")

    if reminder_id in _active_reminders:
        timer = _active_reminders.pop(reminder_id)
        if timer.is_alive():
            timer.cancel()

    print()
    print("=" * 60)
    print("🔔 REMINDER")
    print(message)
    print("=" * 60)
    print()

    try:
        for frequency, duration in [(900, 250), (700, 350), (900, 400)]:
            winsound.Beep(frequency, duration)
            time.sleep(0.1)
    except Exception:
        pass


def is_reminder_command(command):
    text = (command or "").lower().strip()

    if not text:
        return False

    reminder_starts = [
        "remind me",
        "remind",
        "set a reminder",
        "set reminder",
        "show my reminders",
        "list my reminders",
        "cancel reminder",
        "cancel all reminders",
        "cancel reminders",
        "show reminders",
    ]

    for prefix in reminder_starts:
        if text.startswith(prefix):
            return True

    return False


def _extract_message_from_command(command, time_match=None):
    text = command.strip()

    for prefix in [
        "remind me ",
        "remind ",
        "set a reminder ",
        "set reminder ",
    ]:
        prefix_lower = prefix.lower()
        if text.lower().startswith(prefix_lower):
            text = text[len(prefix):].strip()
            break

    if time_match:
        text_after = text[time_match.end():].strip()
        if text_after.startswith("to "):
            return text_after[3:].strip()
        if text_after.startswith("for "):
            return text_after[4:].strip()
        if text_after:
            return text_after

    if " to " in text:
        return text.split(" to ", 1)[1].strip()

    if " for " in text:
        return text.split(" for ", 1)[1].strip()

    return ""


def _parse_relative_reminder(command):
    normalized = command.strip()
    for prefix in [
        "remind me ",
        "remind ",
        "set a reminder ",
        "set reminder ",
    ]:
        if normalized.lower().startswith(prefix.lower()):
            normalized = normalized[len(prefix):].strip()
            break

    match = re.search(
        r"\b(?:in|after)\s+(\d+(?:\.\d+)?)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)\b",
        normalized,
        re.IGNORECASE,
    )

    if not match:
        return None, None

    value = float(match.group(1))
    unit = match.group(2).lower()

    if unit.startswith("second"):
        seconds = value
    elif unit.startswith("minute"):
        seconds = value * 60
    elif unit.startswith("hour"):
        seconds = value * 3600
    else:
        return None, None

    message = _extract_message_from_command(command, match)
    if not message:
        message = "Reminder"

    return seconds, message


def _parse_absolute_time(command):
    match = re.search(
        r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b",
        command,
        re.IGNORECASE,
    )

    if not match:
        return None, None

    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    meridiem = (match.group(3) or "").lower()

    if meridiem == "pm" and hour < 12:
        hour += 12
    elif meridiem == "am" and hour == 12:
        hour = 0

    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        return None, None

    return hour, minute


def _parse_absolute_reminder(command):
    normalized = command.strip()
    for prefix in [
        "remind me ",
        "remind ",
        "set a reminder ",
        "set reminder ",
    ]:
        if normalized.lower().startswith(prefix.lower()):
            normalized = normalized[len(prefix):].strip()
            break

    time_match = re.search(
        r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b",
        normalized,
        re.IGNORECASE,
    )

    if not time_match:
        return None, None

    hour = int(time_match.group(1))
    minute = int(time_match.group(2) or 0)
    meridiem = (time_match.group(3) or "").lower()

    if meridiem == "pm" and hour < 12:
        hour += 12
    elif meridiem == "am" and hour == 12:
        hour = 0

    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        return None, None

    message = _extract_message_from_command(command, time_match)
    if not message:
        message = "Reminder"

    trigger_today = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
    if trigger_today <= datetime.now():
        trigger_today += timedelta(days=1)

    return trigger_today, message


def _list_pending_reminders():
    reminder_list = _read_store()
    pending = []

    for item in reminder_list:
        if item.get("status") == "pending":
            pending.append(item)

    pending.sort(key=lambda item: item.get("trigger_at", ""))
    return pending


def create_relative_reminder(message, seconds):
    seconds = float(seconds)
    if seconds <= 0:
        return "The reminder time must be greater than zero."

    trigger_at = datetime.now() + timedelta(seconds=seconds)
    reminder = _build_reminder(message, trigger_at)
    _save_reminder(reminder)
    _schedule_reminder(reminder)

    return f"Reminder set for {int(seconds)} seconds."


def create_absolute_reminder(message, trigger_at):
    if not isinstance(trigger_at, datetime):
        return "I couldn't understand the reminder time."

    reminder = _build_reminder(message, trigger_at)
    _save_reminder(reminder)
    _schedule_reminder(reminder)

    return f"Reminder set for {trigger_at.strftime('%I:%M %p')}."


def list_reminders():
    pending = _list_pending_reminders()

    if not pending:
        return "You have no reminders set."

    lines = ["Your reminders:"]
    for item in pending:
        reminder_time = datetime.fromisoformat(item["trigger_at"])
        lines.append(
            f"Reminder {item['id']}: {item['message']} — {reminder_time.strftime('%I:%M %p on %A, %B %d')}"
        )

    return "\n".join(lines)


def cancel_reminder(reminder_id):
    try:
        reminder_id = int(reminder_id)
    except ValueError:
        return "Please provide a valid reminder ID."

    reminder_list = _read_store()
    target = None

    for item in reminder_list:
        if int(item.get("id", -1)) == reminder_id:
            target = item
            break

    if target is None:
        return f"Reminder {reminder_id} was not found."

    timer = _active_reminders.pop(reminder_id, None)
    if timer is not None:
        timer.cancel()

    _update_status(reminder_id, "cancelled")
    return f"Reminder {reminder_id} cancelled."


def cancel_all_reminders():
    for reminder_id in list(_active_reminders):
        timer = _active_reminders.pop(reminder_id)
        timer.cancel()

    reminder_list = _read_store()
    for item in reminder_list:
        if item.get("status") == "pending":
            item["status"] = "cancelled"

    _write_store(reminder_list)
    return "All reminders cancelled."


def load_pending_reminders():
    reminder_list = _read_store()

    for reminder in reminder_list:
        if reminder.get("status") != "pending":
            continue

        try:
            trigger_at = datetime.fromisoformat(reminder.get("trigger_at"))
        except (TypeError, ValueError):
            reminder["status"] = "expired"
            continue

        if trigger_at <= datetime.now():
            reminder["status"] = "expired"
            continue

        _schedule_reminder(reminder)

    _write_store(reminder_list)


def process_reminder_command(command):
    text = (command or "").strip()
    if not text:
        return "What should I remind you about, and when?"

    normalized = text.lower()

    if normalized in [
        "list my reminders",
        "show my reminders",
        "show reminders",
        "list reminders",
    ]:
        return list_reminders()

    if normalized.startswith("cancel all reminders"):
        return cancel_all_reminders()

    cancel_match = re.search(r"\bcancel reminder\s+(\d+)\b", normalized, re.IGNORECASE)
    if cancel_match:
        return cancel_reminder(cancel_match.group(1))

    relative_match = _parse_relative_reminder(text)
    if relative_match[0] is not None:
        seconds, message = relative_match
        if not message or message.lower() in {"reminder"}:
            return "What should I remind you about, and when?"
        return create_relative_reminder(message, seconds)

    absolute_info = _parse_absolute_reminder(text)
    if absolute_info[0] is not None:
        trigger_at, message = absolute_info
        if not message or message.lower() in {"reminder"}:
            return "What should I remind you about, and when?"
        return create_absolute_reminder(message, trigger_at)

    if re.search(r"\bremind\b|\breminder\b", normalized):
        return "What should I remind you about, and when?"

    return "I couldn't understand that reminder request."


load_pending_reminders()
