"""
System Information & Control module for Jarvis

Provides functions to:
- Get battery status
- Get CPU usage
- Get memory usage
- Get disk usage
- Get system information
- Check internet connectivity
- Lock/Restart/Shutdown computer (with confirmation for destructive actions)
"""

import os
import subprocess
import socket
import platform
import shutil
from datetime import datetime


# ============================================================
# HELPER: RUN POWERSHELL COMMAND
# ============================================================

def _run_powershell(command):
    """Helper to run PowerShell commands and return parsed output."""
    try:
        result = subprocess.run(
            ["powershell", "-Command", command],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip() if result.returncode == 0 else None
    except Exception:
        return None


# ============================================================
# BATTERY INFORMATION
# ============================================================

def get_battery():
    """
    Get battery information.
    
    Returns battery percentage and charging status.
    On desktop without battery, returns appropriate message.
    """
    try:
        output = _run_powershell("Get-WmiObject -Class Win32_Battery | Select-Object EstimatedChargeRemaining")
        
        if not output or "No Instance" in output or "not found" in output.lower():
            return "This computer does not report battery information."
        
        lines = [line.strip() for line in output.split('\n') if line.strip() and not line.startswith('-')]
        
        battery_percent = None
        for line in lines:
            # Try to extract the number
            if line.isdigit():
                try:
                    battery_percent = int(line)
                    break
                except ValueError:
                    pass
        
        if battery_percent is not None:
            return f"Your battery is at {battery_percent} percent."
        
        return "I couldn't determine your battery status."
    
    except Exception:
        return "I couldn't retrieve battery information."


# ============================================================
# CPU USAGE
# ============================================================

def get_cpu_usage():
    """
    Get current CPU usage percentage.
    """
    try:
        output = _run_powershell("Get-WmiObject -Class Win32_Processor | Select-Object LoadPercentage")
        
        if not output:
            return "I couldn't determine CPU usage."
        
        lines = [line.strip() for line in output.split('\n') if line.strip() and not line.startswith('-')]
        
        for line in lines:
            if line.isdigit():
                cpu_percent = int(line)
                return f"CPU usage is {cpu_percent} percent."
        
        return "I couldn't determine CPU usage."
    
    except Exception:
        return "I couldn't retrieve CPU information."


# ============================================================
# MEMORY USAGE
# ============================================================

def get_memory_usage():
    """
    Get current RAM usage.
    
    Returns used RAM, total RAM, and percentage.
    """
    try:
        total_output = _run_powershell("Get-WmiObject -Class Win32_ComputerSystem | Select-Object TotalPhysicalMemory")
        free_output = _run_powershell("Get-WmiObject -Class Win32_OperatingSystem | Select-Object FreePhysicalMemory")
        
        if not total_output or not free_output:
            return "I couldn't determine memory usage."
        
        # Parse total memory (in bytes from WMI)
        total_lines = [line.strip() for line in total_output.split('\n') if line.strip() and not line.startswith('-')]
        total_bytes = None
        for line in total_lines:
            if line.isdigit():
                total_bytes = int(line)
                break
        
        # Parse free memory (in KB from WMI)
        free_lines = [line.strip() for line in free_output.split('\n') if line.strip() and not line.startswith('-')]
        free_kb = None
        for line in free_lines:
            if line.isdigit():
                free_kb = int(line)
                break
        
        if total_bytes and free_kb is not None:
            # Convert to GB
            # Total is in bytes, free is in KB
            total_gb = total_bytes / (1024 ** 3)
            free_gb = free_kb / (1024 ** 2)  # KB to GB
            used_gb = total_gb - free_gb
            
            percent_used = (used_gb / total_gb) * 100
            
            return f"You're using {used_gb:.1f} GB of RAM out of {total_gb:.1f} GB ({int(percent_used)} percent)."
        
        return "I couldn't determine memory usage."
    
    except Exception:
        return "I couldn't retrieve memory information."


# ============================================================
# DISK USAGE
# ============================================================

def get_disk_usage():
    """
    Get disk usage information.
    
    Returns total, used, and free disk space.
    """
    try:
        # Use shutil.disk_usage for C: drive
        usage = shutil.disk_usage("C:\\")
        
        total_gb = usage.total / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        used_gb = usage.used / (1024 ** 3)
        
        percent_used = (used_gb / total_gb) * 100
        
        return f"You have {free_gb:.1f} GB of free disk space out of {total_gb:.1f} GB total ({int(percent_used)} percent used)."
    
    except Exception:
        return "I couldn't retrieve disk information."


# ============================================================
# SYSTEM INFORMATION
# ============================================================

def get_system_info():
    """
    Get general system information.
    
    Returns OS, computer name, and platform info.
    """
    try:
        os_name = platform.system()
        os_release = platform.release()
        os_version = platform.version()
        processor = platform.processor()
        
        # Get computer name
        computer_name = os.environ.get('COMPUTERNAME', 'Unknown')
        
        info = f"Your system: {os_name} {os_release}. Computer name: {computer_name}. Processor: {processor}."
        return info
    
    except Exception:
        return "I couldn't retrieve system information."


# ============================================================
# INTERNET CONNECTIVITY CHECK
# ============================================================

def check_internet():
    """
    Check if internet connection is available.
    
    Uses a lightweight DNS check.
    """
    try:
        # Try to connect to Google's DNS server
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return "Internet connection is available."
    
    except (socket.error, socket.timeout):
        return "No internet connection detected."
    
    except Exception:
        return "I couldn't check your internet connection."


# ============================================================
# LOCK COMPUTER
# ============================================================

def lock_computer():
    """
    Lock the Windows computer.
    """
    try:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Locking the computer."
    
    except Exception:
        return "I couldn't lock the computer."


# ============================================================
# SHUTDOWN COMPUTER
# ============================================================

def request_shutdown():
    """
    Request shutdown confirmation from user.
    
    Returns a message asking for confirmation.
    """
    return "Are you sure you want to shut down the computer?"


def shutdown_computer():
    """
    Shut down the computer.
    
    This should only be called after user confirmation.
    """
    try:
        os.system("shutdown /s /t 10")
        return "Shutting down the computer."
    
    except Exception:
        return "I couldn't shut down the computer."


# ============================================================
# RESTART COMPUTER
# ============================================================

def request_restart():
    """
    Request restart confirmation from user.
    
    Returns a message asking for confirmation.
    """
    return "Are you sure you want to restart the computer?"


def restart_computer():
    """
    Restart the computer.
    
    This should only be called after user confirmation.
    """
    try:
        os.system("shutdown /r /t 10")
        return "Restarting the computer."
    
    except Exception:
        return "I couldn't restart the computer."


# ============================================================
# TEST/SMOKE TEST
# ============================================================

if __name__ == "__main__":
    print("Testing system_control module...\n")
    
    print("Battery:", get_battery())
    print("CPU:", get_cpu_usage())
    print("Memory:", get_memory_usage())
    print("Disk:", get_disk_usage())
    print("System Info:", get_system_info())
    print("Internet:", check_internet())
    
    print("\nShutdown confirmation:", request_shutdown())
    print("Restart confirmation:", request_restart())
    
    print("\nAll functions executed successfully!")
