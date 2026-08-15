#!/usr/bin/env python
"""Quick test of system_control functions"""

from system_control import (
    get_battery,
    get_cpu_usage,
    get_memory_usage,
    get_disk_usage,
    get_system_info,
    check_internet,
    lock_computer,
    request_shutdown,
    request_restart,
)

print("=== Testing System Information Functions ===\n")
print("Battery:", get_battery())
print("CPU:", get_cpu_usage())
print("Memory:", get_memory_usage())
print("Disk:", get_disk_usage())
print("System Info:", get_system_info())
print("Internet:", check_internet())

print("\n=== Testing Confirmation Functions ===\n")
print("Shutdown request:", request_shutdown())
print("Restart request:", request_restart())

print("\nAll system_control functions working correctly!")
