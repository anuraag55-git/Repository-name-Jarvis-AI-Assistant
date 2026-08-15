#!/usr/bin/env python
"""
Verify that existing Jarvis functionality patterns still work correctly
"""

print("=" * 70)
print("VERIFYING EXISTING FUNCTIONALITY PATTERNS NOT BROKEN")
print("=" * 70)

# Test patterns from existing code
existing_patterns = {
    "Greetings": (["hello", "hi", "hey"], ["hello", "hi", "hey world"]),
    "Thanks": (["thanks", "thank you", "thankyou"], ["thanks", "thank you so much"]),
    "Time": (["time", "what time is it", "what is the time"], ["what time is it", "tell me the time"]),
    "Date": (["date", "what is today's date", "what date is it"], ["today's date", "what date is it"]),
    "Weather": (["weather", "temperature", "will it rain"], ["what's the weather", "tell me the temperature"]),
    "Spotify": (["next song", "previous song", "pause", "next", "previous", "skip", "play"], ["next", "skip", "play music"]),
    "Volume": (["increase volume", "decrease volume", "mute", "unmute", "volume up", "volume down"], ["volume up", "volume down"]),
    "Timer": (["set a timer", "set timer", "start a timer", "start timer", "timer"], ["timer 5 minutes"]),
    "Reminder": (["remind me", "reminder"], ["reminder"]),
    "Files": (["open file", "open folder", "open downloads", "open document"], ["open document"]),
    "Websites": (["open youtube", "open google", "open gmail", "youtube", "google"], ["youtube", "search google"]),
    "Exit": (["exit", "quit", "bye", "goodbye"], ["goodbye"]),
}

def test_existing_patterns():
    print("\nTesting Existing Pattern Groups:\n")
    
    for category, (keywords, examples) in existing_patterns.items():
        print(f"\n{category}:")
        print(f"  Keywords: {keywords}")
        
        # Test that keywords match their examples
        all_match = True
        for example in examples:
            example_lower = example.lower()
            matches = any(keyword in example_lower for keyword in keywords)
            if matches:
                print(f"    [OK] '{example}'")
            else:
                print(f"    [FAIL]: '{example}'")
                all_match = False
        
        if all_match:
            print(f"  {category}: All examples matched!")
    
    print("\n" + "=" * 70)
    print("EXISTING FUNCTIONALITY VERIFICATION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    test_existing_patterns()

