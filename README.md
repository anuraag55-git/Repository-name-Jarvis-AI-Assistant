![Project banner](assets/project-banner.svg)

<div align="center">

# JARVIS — Personal AI Assistant

**A voice-controlled, computer-aware assistant for Windows**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM%20Integration-F55036?style=for-the-badge)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=for-the-badge&logo=windows&logoColor=white)

</div>

## Visual Identity

![JARVIS application logo](assets/logo.png)

The repository currently includes the application logo, but not a verified capture of the running desktop window. A real UI screenshot or screen recording should be added after capturing the application on Windows; this README does not substitute a mockup for a real capture.

## Overview

JARVIS is a Windows desktop assistant built around voice interaction, contextual commands and computer-aware workflows. Its PySide6 interface presents assistant states, system telemetry and multi-step task progress.

The project combines command routing, task orchestration, screen intelligence, application control and safety checks to support practical desktop workflows.

## Key Capabilities

### Desktop interface
- PySide6 graphical interface with an animated assistant core
- Visual states for listening, thinking, observing, planning, acting, verifying, success and error
- Live clock, CPU, memory, battery and active-application information
- Conversation transcript and task-progress display

### Task orchestration
- Multi-step task flow built around **Observe → Reason → Act → Verify**
- Task execution limits and bounded retries
- Pre-action observation and post-action verification
- Target resolution for screen-based actions

### Screen intelligence
- Screen text extraction and OCR
- Active-window and application-title detection
- Text search and target resolution
- Vision-assisted workflows when a compatible vision endpoint is configured

### Desktop workflows
- Browser search
- Application launching and switching
- Spotify playback and volume controls
- System information queries
- Context-aware follow-up commands
- Memory and reminder workflows

### Safety
- Guardrails for destructive system operations
- Explicit protection around shutdown, restart, format and delete-all operations
- Bounded task execution and retry behavior

## Architecture

```mermaid
flowchart TD
    A[Voice or GUI input] --> B[Command router]
    B --> C[Intent and context resolution]
    C --> D[Task agent]
    D --> E[Observe]
    E --> F[Plan and act]
    F --> G[Verify result]
    G --> H[Assistant response]
    E --> I[Screen OCR and vision]
    F --> J[Computer and application control]
    D --> K[Safety bounds]
    K --> F
```

The task agent handles multi-step workflows; direct commands can use the corresponding system, application or memory handlers.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and orchestration |
| PySide6 | Desktop user interface |
| Groq API | LLM-backed reasoning |
| OCR and screen-vision modules | Screen context extraction |
| Windows system integrations | Desktop and system interaction |
| Spotify integration | Optional media controls |

## Installation

### Prerequisites

- Windows 10 or Windows 11
- Python 3.10 or later (the project README records testing with Python 3.13)
- Git
- API credentials for the integrations you intend to use

### 1. Clone

```bash
git clone https://github.com/anuraag55-git/Repository-name-Jarvis-AI-Assistant.git
cd Repository-name-Jarvis-AI-Assistant
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file using the repository's `.env.example` as a guide:

```powershell
Copy-Item .env.example .env
```

Configure the required Groq API key and any optional integration credentials supported by the project. Keep secrets in your local environment; never commit the `.env` file.

### 5. Run

```bash
python main.py
```

Use the desktop interface to type commands or interact through the configured voice workflow.

## Testing

The project includes an automated regression suite. The previously documented verification reported 123 passing tests and successful compilation of 52 Python source files. Re-run the tests against the current checkout to confirm the present status:

```powershell
$env:PYTHONIOENCODING="utf-8"
python -m unittest test_workflows.py test_task_agent.py test_target_resolver.py test_action_verification.py test_task_execution.py test_contextual_intelligence.py test_advanced_screen_intelligence.py test_computer_control.py test_screen_1_0.py test_screen_ocr.py test_screen_vision.py test_system_commands.py test_patterns.py test_existing.py test_search_2_0.py test_memory.py test_memory_2_0.py
```

## Security and Privacy

- Store API keys in environment variables.
- Review optional integrations before enabling them.
- Keep destructive operations behind confirmation and safety controls.
- Screen access and computer control should be used only with the user's authorization.

## Known Limitations

- Some visual analysis workflows require a configured vision-capable model endpoint.
- Spotify controls depend on an active desktop session or valid Spotify API credentials.
- Application behavior can vary with Windows configuration, permissions and installed software.

## Future Improvements

- Add current screenshots or a short demonstration video
- Document voice activation and supported commands in a quick-reference guide
- Add a configuration table for all environment variables
- Provide platform and dependency compatibility checks

---

<div align="center">

**JARVIS — A smarter interface for everyday desktop workflows.**

</div>
