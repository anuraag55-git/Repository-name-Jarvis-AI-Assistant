import re
import screen_control

try:
    import winocr
except ImportError:
    winocr = None


# ============================================================
# EXTRACT STRUCTURED OCR DATA
# ============================================================

def extract_ocr_data(image=None, lang="en-US"):
    """
    Perform Windows Native OCR on a PIL Image.
    If image is None, captures current screen using screen_control.capture_screen().
    Returns structured data dict:
    {
        "text": str,
        "language": str,
        "word_count": int,
        "lines": list,
        "error": str or None
    }
    """
    if image is None:
        image = screen_control.capture_screen()

    if image is None:
        return {
            "text": "",
            "language": lang,
            "word_count": 0,
            "lines": [],
            "error": "Unable to capture screen."
        }

    if winocr is None:
        return {
            "text": "",
            "language": lang,
            "word_count": 0,
            "lines": [],
            "error": "Windows OCR module is not available."
        }

    try:
        # Perform Windows Native OCR in-memory
        res = winocr.recognize_pil_sync(image, lang=lang)
        full_text = res.get("text", "").strip()
        lines_data = res.get("lines", [])

        total_words = 0
        cleaned_lines = []

        for line_item in lines_data:
            line_text = line_item.get("text", "").strip()
            words_list = line_item.get("words", [])
            total_words += len(words_list)

            cleaned_words = []
            for w in words_list:
                cleaned_words.append({
                    "text": w.get("text", ""),
                    "bounding_rect": w.get("bounding_rect", {})
                })

            if line_text:
                cleaned_lines.append({
                    "text": line_text,
                    "words": cleaned_words
                })

        return {
            "text": full_text,
            "language": lang,
            "word_count": total_words,
            "lines": cleaned_lines,
            "error": None
        }

    except Exception as e:
        print("Windows OCR Error:", e)
        # Graceful fallback if specific language is missing or OCR fails
        try:
            res = winocr.recognize_pil_sync(image)
            full_text = res.get("text", "").strip()
            lines_data = res.get("lines", [])
            return {
                "text": full_text,
                "language": "default",
                "word_count": len(full_text.split()),
                "lines": [{"text": l.get("text", "")} for l in lines_data if l.get("text")],
                "error": None
            }
        except Exception as inner_e:
            print("Windows OCR Fallback Error:", inner_e)
            return {
                "text": "",
                "language": lang,
                "word_count": 0,
                "lines": [],
                "error": str(e)
            }


# ============================================================
# EXTRACT PLAIN TEXT
# ============================================================

def extract_text(image=None, lang="en-US"):
    """
    Perform OCR and return clean extracted text string.
    If image is None, captures the current screen.
    Does NOT save images to disk.
    """
    data = extract_ocr_data(image=image, lang=lang)
    return data.get("text", "").strip()


# ============================================================
# EXTRACT TEXT FROM SCREEN
# ============================================================

def extract_text_from_screen(bbox=None, lang="en-US"):
    """
    Capture full screen or bounding box and extract visible text.
    """
    img = screen_control.capture_screen(bbox=bbox)
    return extract_text(image=img, lang=lang)


# ============================================================
# EXTRACT TEXT FROM ACTIVE WINDOW
# ============================================================

def extract_text_from_active_window(lang="en-US"):
    """
    Capture foreground active window and extract visible text.
    Returns tuple: (extracted_text, window_title)
    """
    img, title = screen_control.capture_active_window()
    text = extract_text(image=img, lang=lang)
    return text, title


# ============================================================
# VOICE OUTPUT FORMATTER & SUMMARIZER
# ============================================================

def summarize_ocr_text(text, window_title=None, error_mode=False):
    """
    Format extracted OCR text into a natural, concise voice response.
    Handles long text, error line prioritization, and empty text.
    """
    text = text.strip() if text else ""

    if not text:
        if window_title:
            return f"I couldn't read any text from the window '{window_title}'."
        return "I couldn't read any text from the screen."

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # Priority 1: Error mode requested ("what does this error say?")
    if error_mode:
        error_keywords = [
            "error", "exception", "failed", "warning", "cannot",
            "critical", "denied", "invalid", "not found", "crash", "syntaxerror"
        ]
        matching_lines = []
        for line in lines:
            if any(re.search(r"\b" + kw + r"\b", line, re.IGNORECASE) for kw in error_keywords):
                matching_lines.append(line)

        if matching_lines:
            selected_error = " ".join(matching_lines[:3])
            if len(selected_error) > 200:
                selected_error = selected_error[:200] + "..."
            return f"The screen shows an error: {selected_error}"

    # Priority 2: Concise short text
    word_count = len(text.split())
    if word_count <= 40:
        clean_speech_text = " ".join(lines)
        if window_title:
            return f"The active window '{window_title}' says: {clean_speech_text}"
        return f"The screen says: {clean_speech_text}"

    # Priority 3: Long text summary (do not read hundreds of words aloud)
    top_snippet = " ".join(lines[:4])
    if len(top_snippet) > 180:
        top_snippet = top_snippet[:180] + "..."

    prefix = f"The active window '{window_title}'" if window_title else "The screen"
    return f"{prefix} contains about {word_count} words of text. Top visible text: {top_snippet}"
