"""
startup_control.py — Windows Startup Registry Manager for Jarvis

Provides per-user HKCU registry autostart management for launching Jarvis quietly
when Windows boots up.
"""

import sys
import os
import winreg

APP_NAME = "JarvisAssistant"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _get_target_launch_command() -> str:
    """Dynamically resolves absolute path to python/pythonw.exe and main.py."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    main_py = os.path.join(current_dir, "main.py")

    # Prefer pythonw.exe in virtual environment to prevent terminal popup on Windows boot
    venv_pythonw = os.path.join(current_dir, ".venv", "Scripts", "pythonw.exe")
    venv_python = os.path.join(current_dir, ".venv", "Scripts", "python.exe")

    if os.path.exists(venv_pythonw):
        python_exe = venv_pythonw
    elif os.path.exists(venv_python):
        python_exe = venv_python
    else:
        python_exe = sys.executable

    return f'"{python_exe}" "{main_py}"'


def enable_autostart() -> bool:
    """Enables per-user Windows autostart via HKCU Run registry key."""
    try:
        cmd = _get_target_launch_command()
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_WRITE) as key:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
        return True
    except Exception as e:
        print(f"[StartupControl] Error enabling autostart: {e}")
        return False


def disable_autostart() -> bool:
    """Disables Windows autostart by removing HKCU Run registry key."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_WRITE) as key:
            winreg.DeleteValue(key, APP_NAME)
        return True
    except FileNotFoundError:
        return True
    except Exception as e:
        print(f"[StartupControl] Error disabling autostart: {e}")
        return False


def is_autostart_enabled() -> bool:
    """Checks if autostart key is enabled in Windows registry."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, APP_NAME)
            return bool(val)
    except FileNotFoundError:
        return False
    except Exception:
        return False
