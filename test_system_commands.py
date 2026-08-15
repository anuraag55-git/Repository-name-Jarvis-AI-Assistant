#!/usr/bin/env python
"""Test system information and control command routing"""

from commands import execute

print("=" * 70)
print("TESTING SYSTEM INFORMATION COMMANDS")
print("=" * 70)

test_cases = [
    ("what is my battery level", "Battery"),
    ("how much battery do i have", "Battery"),
    ("check battery", "Battery"),
    ("what's my cpu usage", "CPU"),
    ("how much cpu am i using", "CPU"),
    ("how much ram am i using", "Memory"),
    ("what's my memory usage", "Memory"),
    ("how much disk space do i have", "Disk"),
    ("how much free space do i have", "Disk"),
    ("tell me about my computer", "System"),
    ("what's my system information", "System"),
    ("is my internet working", "Internet"),
    ("am i connected to the internet", "Internet"),
]

print("\nTesting System Information Commands:\n")
for command, expected_type in test_cases:
    print(f"Command: '{command}'")
    result = execute(command)
    print(f"Response: {result}\n")

print("=" * 70)
print("TESTING SYSTEM CONTROL - LOCK COMPUTER")
print("=" * 70)

print("\nCommand: 'lock my computer'")
result = execute("lock my computer")
print(f"Response: {result}\n")

print("=" * 70)
print("TESTING SYSTEM CONTROL - CONFIRMATION FLOW")
print("=" * 70)

print("\nTesting shutdown confirmation flow:")
print("Step 1: Request shutdown")
result1 = execute("shutdown my computer")
print(f"Response: {result1}")

print("\nStep 2: User says 'no'")
result2 = execute("no")
print(f"Response: {result2}")

print("\nStep 3: Request shutdown again")
result3 = execute("shut down the computer")
print(f"Response: {result3}")

print("\nStep 4: User says 'cancel'")
result4 = execute("cancel")
print(f"Response: {result4}")

print("\nTesting restart confirmation flow:")
print("Step 1: Request restart")
result5 = execute("restart my computer")
print(f"Response: {result5}")

print("\nStep 2: User says 'no'")
result6 = execute("no")
print(f"Response: {result6}")

print("\n" + "=" * 70)
print("TESTING EXISTING FUNCTIONALITY - ENSURE NO BREAKAGE")
print("=" * 70)

existing_tests = [
    ("what time is it", "Time"),
    ("what is today's date", "Date"),
    ("increase volume", "Volume"),
    ("set timer for 5 seconds", "Timer"),
    ("remind me in 10 seconds to test", "Reminder"),
]

print("\nVerifying existing functionality still works:\n")
for command, feature in existing_tests:
    print(f"Command: '{command}' ({feature})")
    result = execute(command)
    print(f"Response: {result}\n")

print("=" * 70)
print("TEST COMPLETE")
print("=" * 70)
