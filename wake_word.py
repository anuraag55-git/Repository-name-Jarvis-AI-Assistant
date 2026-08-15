import re


def normalize_text(text: str) -> str:
    """Normalizes text by lowercasing, converting punctuation to spaces, and collapsing whitespace."""
    if not text:
        return ""
    # Lowercase
    text = text.lower()
    # Convert punctuation to spaces
    text = re.sub(r"[^\w\s]", " ", text)
    # Collapse spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text


# Pattern matching wake phrase at start of normalized text:
# Matches: "jarvis", "hey jarvis", "hi jarvis", "hello jarvis", "okay jarvis", "ok jarvis"
WAKE_PREFIX_PATTERN = re.compile(r"^(hey|hi|hello|okay|ok)?\s*jarvis\b", re.IGNORECASE)


def is_wake_word(text: str) -> bool:
    """Checks if transcribed text contains a wake-word phrase at the beginning."""
    clean_text = normalize_text(text)
    if not clean_text:
        return False
    return bool(WAKE_PREFIX_PATTERN.search(clean_text))


def extract_command_after_wake(text: str) -> str:
    """
    Extracts any command phrase spoken immediately following the wake word.
    Example: "Hey Jarvis open Chrome" -> "open Chrome"
             "Hey Jarvis" -> ""
    """
    clean_text = normalize_text(text)
    if not clean_text:
        return ""

    match = WAKE_PREFIX_PATTERN.search(clean_text)
    if match:
        remainder = clean_text[match.end():].strip()
        return remainder

    return ""

