# 🤖 JARVIS — Personal AI Assistant

Jarvis is an advanced, voice-controlled, computer-aware personal AI assistant built for Windows. It features multi-step task execution, screen OCR & vision, target-based computer control, contextual conversation intelligence, and a futuristic PySide6 desktop GUI.

---

## 🌟 Key Features

1. **Futuristic PySide6 Desktop GUI**:
   - Central animated AI Core (`Orb`) supporting 9 visual states (`IDLE`, `LISTENING`, `THINKING`, `OBSERVING`, `PLANNING`, `ACTING`, `VERIFYING`, `SUCCESS`, `ERROR`).
   - Live telemetry metrics (Clock, CPU %, RAM %, Battery %, Active Application tracking).
   - Multi-step `TaskAgent` progress panel (`✓ Understand`, `✓ Plan`, `● Act`, `○ Verify`).
   - Scrollable conversation transcript feed.

2. **Task Agent Orchestration (Observe → Reason → Act → Verify)**:
   - Autonomous multi-step task execution layer (`task_agent.py`).
   - Safety bounds (`MAX_ACTIONS = 10`, `MAX_RETRIES = 2`, `TASK_TIMEOUT = 30.0s`).
   - Automatic pre-action observation & post-action verification (`action_verification.py`).

3. **Advanced Screen Intelligence & OCR**:
   - Structured screen context extraction (`screen_vision.py`, `screen_ocr.py`).
   - Active window & application title detection.
   - Screen text-search and target resolution (`target_resolver.py`).

4. **Contextual Application Intelligence**:
   - Short-term turn-aware context resolution (e.g., "Open Spotify" $\rightarrow$ "Play synthwave").
   - Bounded context TTL expiry (120 seconds). Non-persistent session memory.

5. **Practical Workflows**:
   - **Browser Search**: `"Open Chrome and search for Python internships"`, `"Search Chrome for Python internships"`.
   - **Spotify Control**: Playback, volume, track search, pause/resume.
   - **Application Control**: Open, switch, and inspect active applications.
   - **Screen Assistance**: `"What is on my screen?"`, `"Read my screen"`, `"What does this error say?"`.
   - **System Assistance**: Battery, CPU, RAM, Disk, Internet, Volume.
   - **Memory 2.0 & Reminders**: Long-term user preferences & relative/absolute scheduled reminders.

6. **Safety & Destructive Action Protections**:
   - Hardened protection blocking unconfirmed `shutdown`, `restart`, `reboot`, `format`, or `delete_all` operations.

---

## 🏗️ Architecture Overview

```
Voice Input / GUI Command
          │
          ▼
   command_router.py ──(Intent Detection & AI Correction)
          │
          ▼
     commands.py ───────(Command Handler & Task Dispatcher)
          │
          ├──────────────────────────┐
          ▼                          ▼
    task_agent.py             Direct Control
 (Observe-Reason-Act-Verify) (System/Spotify/Memory)
          │                          │
   ┌──────┴──────┐                   │
   ▼             ▼                   │
target_resolver  action_verification │
   │             │                   │
   └──────┬──────┘                   │
          ▼                          ▼
 screen_vision / computer_control / ui_controller
                                     │
                                     ▼
                               PySide6 GUI
```

---

## 💻 Installation & Setup

### Prerequisites
* Windows 10 / 11
* Python 3.10+ (Tested on Python 3.13)

### Installation Steps
1. Clone repository:
   ```bash
   git clone https://github.com/anuraag55-git/Repository-name-Jarvis-AI-Assistant.git
   cd Repository-name-Jarvis-AI-Assistant
   ```

2. Create virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   Copy `.env.example` to `.env` and fill in your API credentials:
   ```bash
   copy .env.example .env
   ```
   * `GROQ_API_KEY`: Required for Groq AI reasoning.
   * `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET`: Optional for Spotify integration.

---

## 🚀 Running Jarvis

Start Jarvis with the PySide6 GUI:
```bash
python main.py
```

Say **"Hey Jarvis"** or type commands directly into the assistant.

---

## 🧪 Testing & Verification

Run the full automated 123-test regression suite:
```bash
$env:PYTHONIOENCODING="utf-8"
python -m unittest test_workflows.py test_task_agent.py test_target_resolver.py test_action_verification.py test_task_execution.py test_contextual_intelligence.py test_advanced_screen_intelligence.py test_computer_control.py test_screen_1_0.py test_screen_ocr.py test_screen_vision.py test_system_commands.py test_patterns.py test_existing.py test_search_2_0.py test_memory.py test_memory_2_0.py
```

### Verified Test Summary
* **Python File Compilation**: 52/52 source files compiled cleanly (0 syntax errors).
* **Automated Regression Suite**: 123/123 tests passed (0 failures).

---

## 🔒 Safety & Privacy
* Hardcoded API keys are prohibited; all credentials load safely via environment variables.
* Destructive actions (`shutdown`, `format`, `delete`) require explicit confirmation or are blocked by safety rules.
* Short-term conversation context auto-expires after 120s and is never persisted to `memory.json`.

---

## 📌 Known Limitations
* Graphical visual analysis without visible screen text requires a Vision LLM endpoint configured via `GROQ_API_KEY`.
* Spotify playback controls depend on an active Spotify desktop application session or Spotify Web API credentials.
