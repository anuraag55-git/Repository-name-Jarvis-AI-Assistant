import os
import subprocess


# ============================================================
# APPLICATION PATHS
# ============================================================

APP_PATHS = {

    # Chrome
    "chrome":
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",

    "google chrome":
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",

    # VS Code
    "vscode":
        r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe",

    "vs code":
        r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe",

    "visual studio code":
        r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe",

    # Windows applications
    "notepad":
        "notepad.exe",

    "calculator":
        "calc.exe",

    "calc":
        "calc.exe",

    "file explorer":
        "explorer.exe",

    "explorer":
        "explorer.exe",

    # Common Windows apps
    "paint":
        "mspaint.exe",

    "wordpad":
        "write.exe",

}


# ============================================================
# APPLICATION ALIASES
# ============================================================

APP_ALIASES = {

    "google chrome": "chrome",

    "chrome browser": "chrome",

    "visual studio code": "vscode",

    "vs code": "vscode",

    "code": "vscode",

    "calc": "calculator",

    "windows calculator": "calculator",

    "explorer": "file explorer",

    "windows explorer": "file explorer",

}


# ============================================================
# NORMALIZE APP NAME
# ============================================================

def normalize_app_name(app_name):

    app_name = app_name.lower().strip()

    # Remove common words
    prefixes = [
        "the ",
        "app ",
        "application ",
    ]

    for prefix in prefixes:

        if app_name.startswith(prefix):

            app_name = app_name[
                len(prefix):
            ].strip()

    # Apply aliases
    if app_name in APP_ALIASES:

        app_name = APP_ALIASES[app_name]

    return app_name


# ============================================================
# OPEN APPLICATION
# ============================================================

def open_app(app_name):

    app_name = normalize_app_name(app_name)

    print(
        "APP REQUEST:",
        app_name
    )

    # --------------------------------------------------------
    # SPOTIFY
    # --------------------------------------------------------

    if app_name == "spotify":

        print(
            "Spotify command detected"
        )

        try:

            os.system(
                "start spotify:"
            )

            print(
                "Spotify launch command sent"
            )

            return "Opening Spotify."

        except Exception as e:

            print(
                "Spotify Error:",
                e
            )

            return "Spotify could not be opened."

    # --------------------------------------------------------
    # FIND APPLICATION
    # --------------------------------------------------------

    if app_name not in APP_PATHS:

        return (
            f"I couldn't find {app_name}."
        )

    path = os.path.expandvars(
        APP_PATHS[app_name]
    )

    print(
        "Launching:",
        path
    )

    # --------------------------------------------------------
    # LAUNCH
    # --------------------------------------------------------

    try:

        subprocess.Popen(
            path
        )

        return (
            f"Opening {app_name}."
        )

    except Exception as e:

        print(
            "Application Error:",
            e
        )

        return (
            f"I couldn't open {app_name}."
        )