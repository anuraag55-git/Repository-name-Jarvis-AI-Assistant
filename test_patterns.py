#!/usr/bin/env python
"""
Standalone test to verify system command patterns are correct
without needing to import the full commands module
"""

import re

# Test data - system information queries
battery_queries = [
    "what is my battery level",
    "how much battery do i have",
    "check battery",
    "battery",
    "battery level",
]

cpu_queries = [
    "what's my cpu usage",
    "how much cpu am i using",
    "cpu usage",
    "cpu",
]

memory_queries = [
    "how much ram am i using",
    "how much memory am i using",
    "what's my memory usage",
    "ram",
    "memory",
]

disk_queries = [
    "how much disk space do i have",
    "how much free space do i have",
    "disk space",
    "storage",
    "free disk",
]

system_queries = [
    "tell me about my computer",
    "what's my system information",
    "system information",
    "system info",
]

internet_queries = [
    "is my internet working",
    "am i connected to the internet",
    "internet",
    "internet connection",
]

# Test data - system controls
lock_queries = [
    "lock my computer",
    "lock the computer",
    "lock",
]

shutdown_queries = [
    "shutdown my computer",
    "shut down my computer",
    "shutdown",
    "shut down",
]

restart_queries = [
    "restart my computer",
    "restart",
    "reboot",
]

def test_patterns():
    """Test that patterns match correctly"""
    
    print("=" * 70)
    print("TESTING SYSTEM INFORMATION PATTERN MATCHING")
    print("=" * 70)
    
    # Battery tests
    print("\nBattery Pattern Tests:")
    battery_words = ["battery level", "battery", "check battery", "how much battery"]
    for query in battery_queries:
        matches = any(word in query for word in battery_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # CPU tests
    print("\nCPU Pattern Tests:")
    cpu_words = ["cpu usage", "cpu", "processor usage", "processor", "how much cpu"]
    for query in cpu_queries:
        matches = any(word in query for word in cpu_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Memory tests
    print("\nMemory Pattern Tests:")
    memory_words = ["ram", "memory", "ram usage", "memory usage", "how much memory", "how much ram"]
    for query in memory_queries:
        matches = any(word in query for word in memory_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Disk tests
    print("\nDisk Pattern Tests:")
    disk_words = ["disk space", "storage", "disk", "free space", "free disk", "how much disk", "how much storage"]
    for query in disk_queries:
        matches = any(word in query for word in disk_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # System info tests
    print("\nSystem Information Pattern Tests:")
    system_words = ["system information", "system info", "computer information", "about my computer", "tell me about my computer"]
    for query in system_queries:
        matches = any(word in query for word in system_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Internet tests
    print("\nInternet Pattern Tests:")
    internet_words = ["internet", "internet connection", "internet working", "am i connected", "connected to internet"]
    for query in internet_queries:
        matches = any(word in query for word in internet_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Lock tests
    print("\nLock Pattern Tests:")
    lock_pattern = "(\"lock computer\" in command or \"lock my computer\" in command or \"lock the computer\" in command or command == \"lock\")"
    for query in lock_queries:
        matches = ("lock computer" in query or "lock my computer" in query or "lock the computer" in query or query == "lock")
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Shutdown tests
    print("\nShutdown Pattern Tests:")
    for query in shutdown_queries:
        matches = ("shutdown" in query or "shut down" in query or "power off" in query)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    # Restart tests
    print("\nRestart Pattern Tests:")
    for query in restart_queries:
        matches = ("restart" in query or "reboot" in query)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{query}'")
    
    print("\n" + "=" * 70)
    print("CONFIRMATION FLOW PATTERN TESTS")
    print("=" * 70)
    
    confirmation_words = ["yes", "confirm", "do it", "okay", "ok", "sure"]
    rejection_words = ["no", "cancel", "don't", "dont", "stop"]
    
    confirmations = ["yes", "confirm", "do it", "okay"]
    rejections = ["no", "cancel", "stop"]
    
    print("\nConfirmation Pattern Tests:")
    for word in confirmations:
        matches = any(w in word for w in confirmation_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{word}'")
    
    print("\nRejection Pattern Tests:")
    for word in rejections:
        matches = any(w in word for w in rejection_words)
        status = "✓ PASS" if matches else "✗ FAIL"
        print(f"{status}: '{word}'")
    
    print("\n" + "=" * 70)
    print("ALL PATTERN TESTS COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    test_patterns()
