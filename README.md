![JARVIS project banner](assets/project-banner.svg)

# JARVIS — Windows Desktop Voice Assistant

**A Python desktop assistant with wake-word listening, speech input/output, command routing, screen awareness and bounded task execution.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-41CD52?logo=qt&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM%20API-F55036)
![Windows](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D4)

## Overview

JARVIS is a Windows-focused desktop assistant. The application combines a PySide6 interface with a background voice loop, wake-word detection, speech recognition, text-to-speech and a command layer for desktop tasks. AI-backed reasoning is used for natural-language requests; deterministic commands are routed locally where possible.

The repository also contains screen OCR / vision helpers, application and system controls, memory, reminders and a task execution layer. Capabilities depend on Windows permissions, installed applications and configured external services.

## Voice interaction and task flow

<p align="center">
  <img src="assets/workflow-overview.svg" alt="JARVIS · WINDOWS DESKTOP ASSISTANT — workflow diagram" width="100%">
</p>

```mermaid
flowchart TD
  A[Microphone input] --> B[Listener / speech recognition]
  B --> C[Wake-word detection]
  C -->|Wake phrase| D[Show PySide6 assistant]
  D --> E[Command routing]
  E --> F{Command type}
  F -->|Deterministic| G[Local command handler]
  F -->|Reasoning| H[Groq-backed AI brain]
  F -->|Multi-step task| I[Observe → Reason → Act → Verify]
  I --> J[Screen context and target resolution]
  J --> K[Computer / app action]
  K --> L[Action verification]
  G --> M[Assistant response]
  H --> M
  L --> M
  M --> N[Speech output]
  N --> O[Return to wake listening]
```

The main loop in `main.py` creates the Qt application, starts the background wake service and connects the listener, speaker and UI state signals. The assistant can return to a hidden sleep state after inactivity or a completed command.

## Implemented capabilities

- **Voice interface:** background microphone listening, wake-word recognition and spoken responses.
- **Desktop UI:** PySide6 windows, assistant orb / status states, transcript and system-tray integration.
- **Command routing:** deterministic handling for common app, volume, media and system-information commands, with AI-assisted reasoning for broader requests.
- **Screen intelligence:** active-window context, OCR, text search and screen-vision helpers.
- **Task execution:** multi-step task planning, target resolution, pre/post observations and action outcome verification.
- **Desktop integrations:** application launch, file and folder workflows, system controls, browser search and optional Spotify controls.
- **Personal workflow helpers:** conversation context, memory and reminders.
- **Safety:** bounded retries and checks around destructive or high-impact system operations.

## Technology

| Component | Role |
|---|---|
| Python | Application and orchestration |
| PySide6 | Desktop UI |
| Groq SDK | External LLM-backed reasoning |
| faster-whisper / sounddevice / soundfile | Speech-recognition and audio dependencies |
| edge-tts / pygame | Speech output |
| WinOCR and screen modules | Windows screen text extraction |
| psutil | System telemetry |
| Requests / DDGS | HTTP and search integrations |

## Requirements

- Windows 10 or Windows 11 (the code uses Windows-specific application, OCR and system integrations).
- Python 3.10+; the repository has previously been used with Python 3.13, but compatibility should be checked against the installed audio and OCR packages.
- Microphone and audio output.
- Internet connection and a Groq API key for AI-backed features.
- Optional Spotify developer credentials for Spotify API workflows.

## Installation

Clone the repository:

```powershell
git clone https://github.com/anuraag55-git/Repository-name-Jarvis-AI-Assistant.git
cd Repository-name-Jarvis-AI-Assistant
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure local credentials:

```powershell
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env`. Spotify integration is optional; configure `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` and `SPOTIFY_REDIRECT_URI` only if using those features. Keep `.env` private and never commit real credentials.

## Run

From the repository root:

```powershell
python main.py
```

Allow microphone access when Windows prompts. Use the configured wake phrase or the desktop interface to submit a command. On startup, diagnostic output is written to `data/jarvis_startup.log`.

## Repository map

| Path | Purpose |
|---|---|
| `main.py` | Application entry point, Qt startup and background voice engine |
| `listener.py`, `wake_word.py` | Microphone listening and wake phrase handling |
| `speech.py` | Text-to-speech wrapper |
| `commands.py`, `command_router.py` | Command dispatch and deterministic classification |
| `ai_brain.py` | LLM-backed response generation |
| `task_agent.py`, `task_execution.py` | Multi-step task planning and execution |
| `action_verification.py` | Outcome verification and bounded retries |
| `screen_ocr.py`, `screen_vision.py`, `screen_control.py` | Screen context, OCR and interaction helpers |
| `computer_control.py`, `system_control.py` | Desktop and system operations |
| `gui/` | PySide6 interface components |
| `memory.py`, `reminder_control.py` | Memory and reminder workflows |
| `requirements.txt`, `.env.example` | Dependencies and configuration template |

## Testing

The repository contains Python `unittest` modules covering task workflows, command routing, screen intelligence, memory, target resolution, computer control and action verification.

Run the full available suite from the repository root:

```powershell
$env:PYTHONIOENCODING = "utf-8"
python -m unittest discover -p "test*.py" -v
```

Some tests mock Windows and external integrations; a passing unit test does not establish that microphone, OCR, Spotify or desktop automation works on every machine. **Tests were not executed as part of this GitHub documentation pass**, so no current pass count is asserted.

## Screenshots and demonstration

The repository contains application artwork in `assets/logo.png` and `assets/jarvis.ico`. These are identity assets, not screenshots of a running desktop session. A verified Windows runtime capture is not currently included; no mock interface image is presented as runtime evidence.

## Security and privacy

- Keep API keys and OAuth secrets in local environment configuration.
- Grant microphone, screen-capture and computer-control permissions intentionally.
- Review commands before enabling workflows that modify files or system settings.
- Do not run the assistant with elevated privileges unless a specific operation requires it.
- Use the confirmation and verification mechanisms for destructive operations.

## Known limitations

- Windows-specific modules mean this is not a cross-platform desktop application.
- Speech, OCR, screen vision, Spotify and AI reasoning depend on device configuration and external services.
- Some vision workflows require a compatible configured endpoint.
- Desktop actions can behave differently across Windows versions, display scaling and application layouts.
- No claim of runtime verification is made by this documentation change.

## Future work

- Add a verified Windows screen recording and setup walkthrough.
- Document the supported wake phrase and command catalogue.
- Add dependency compatibility checks and optional-feature diagnostics.
- Expand end-to-end tests using controlled Windows test environments.

## Author

**Popuri Anuraag** · [GitHub](https://github.com/anuraag55-git)
