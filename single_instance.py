"""
single_instance.py — Single Instance Process Lock Manager for Jarvis

Prevents duplicate instances of Jarvis from launching simultaneously using PySide6 QLockFile.
If a second instance is started, it detects the lock and terminates gracefully.
"""

import os
import tempfile
from PySide6.QtCore import QLockFile


class SingleInstanceLock:

    def __init__(self, lock_name: str = "jarvis_assistant.lock"):
        self.lock_path = os.path.join(tempfile.gettempdir(), lock_name)
        self.lock_file = QLockFile(self.lock_path)
        self.lock_file.setStaleLockTime(30000) # 30s stale lock recovery

    def acquire(self) -> bool:
        """Attempts to acquire the single-instance lock. Returns True if successful."""
        return self.lock_file.tryLock(100)

    def release(self):
        """Releases the lock file on clean application exit."""
        if self.lock_file.isLocked():
            self.lock_file.unlock()
