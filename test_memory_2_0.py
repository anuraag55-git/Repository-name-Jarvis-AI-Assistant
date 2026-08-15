#!/usr/bin/env python
"""
Comprehensive test for Memory 2.0 functionality
Tests all memory operations and backward compatibility
"""

import os
import json
from memory import Memory

MEMORY_FILE = os.path.join("data", "memory.json")

def reset_memory():
    """Reset memory to fresh state for testing."""
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)

def test_basic_operations():
    """Test basic remember/recall operations."""
    print("\n" + "=" * 70)
    print("TEST 1: BASIC REMEMBER/RECALL")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Test remember
    print("\n1a. Store memory: 'Remember that my favorite language is Python'")
    mem.store_memory("favorite language", "Python")
    print("   [OK] Memory stored")
    
    # Test recall
    print("\n1b. Recall: 'What is my favorite language?'")
    recalled = mem.recall("favorite language")
    assert recalled == "Python", f"Expected 'Python', got '{recalled}'"
    print(f"   [OK] Recalled: {recalled}")
    
    # Test backward compatibility
    print("\n1c. Backward compatibility - recall() method")
    value = mem.recall("favorite language")
    assert value == "Python"
    print(f"   [OK] recall() works: {value}")
    
    print("\n[OK] TEST 1 PASSED")

def test_update_capability():
    """Test that memories are updated, not duplicated."""
    print("\n" + "=" * 70)
    print("TEST 2: UPDATE CAPABILITY (No Duplicates)")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store initial memory
    print("\n2a. Store: 'favorite language is Python'")
    mem.store_memory("favorite language", "Python")
    print("   [OK] Memory stored")
    
    # Update the memory
    print("\n2b. Update: 'favorite language is Java'")
    mem.store_memory("favorite language", "Java")
    print("   [OK] Memory updated")
    
    # Verify updated value
    print("\n2c. Recall and verify")
    value = mem.recall("favorite language")
    assert value == "Java", f"Expected 'Java', got '{value}'"
    print(f"   [OK] Current value: {value}")
    
    # Verify no duplicates
    print("\n2d. Verify no duplicate entries in structured data")
    lang_count = sum(1 for m in mem.structured_data if m.get("key", "").lower() == "favorite language")
    assert lang_count == 1, f"Expected 1 entry, found {lang_count}"
    print(f"   [OK] Only {lang_count} entry exists (no duplicates)")
    
    print("\n[OK] TEST 2 PASSED")

def test_categorization():
    """Test automatic memory categorization."""
    print("\n" + "=" * 70)
    print("TEST 3: AUTOMATIC CATEGORIZATION")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store memories in different categories
    test_cases = [
        ("favorite language", "Python", "technology"),
        ("favorite color", "blue", "preferences"),
        ("job title", "Developer", "work"),
        ("university", "MIT", "study"),
        ("identity", "a vegetarian", "identity"),
    ]
    
    for key, value, expected_category in test_cases:
        print(f"\n3a. Store: '{key}' = '{value}'")
        mem.store_memory(key, value)
        
        # Find the memory and check category
        found = False
        for m in mem.structured_data:
            if m.get("key", "").lower() == key.lower():
                category = m.get("category")
                print(f"   Assigned category: {category}")
                assert category == expected_category, f"Expected {expected_category}, got {category}"
                found = True
                break
        
        assert found, f"Memory '{key}' not found"
        print(f"   [OK] Correctly categorized as '{expected_category}'")
    
    print("\n[OK] TEST 3 PASSED")

def test_forget_memory():
    """Test forgetting individual memories."""
    print("\n" + "=" * 70)
    print("TEST 4: FORGET INDIVIDUAL MEMORIES")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store some memories
    print("\n4a. Store three memories")
    mem.store_memory("favorite language", "Python")
    mem.store_memory("favorite color", "blue")
    mem.store_memory("favorite game", "Fortnite")
    print("   [OK] Stored 3 memories")
    
    # Forget one
    print("\n4b. Forget 'favorite language'")
    forgotten = mem.forget_memory("favorite language")
    assert forgotten, "forget_memory should return True"
    print("   [OK] Memory forgotten")
    
    # Verify it's gone
    print("\n4c. Verify memory is gone")
    value = mem.recall("favorite language")
    assert value is None, f"Expected None, got '{value}'"
    print("   [OK] Memory is gone (recall returns None)")
    
    # Verify others remain
    print("\n4d. Verify other memories remain")
    color = mem.recall("favorite color")
    game = mem.recall("favorite game")
    assert color == "blue"
    assert game == "Fortnite"
    print(f"   [OK] Other memories intact: color={color}, game={game}")
    
    # Test forgetting non-existent memory
    print("\n4e. Try to forget non-existent memory")
    result = mem.forget_memory("non existent")
    assert not result, "Should return False for non-existent memory"
    print("   [OK] Correctly returned False for non-existent memory")
    
    print("\n[OK] TEST 4 PASSED")

def test_list_all_memories():
    """Test listing all memories."""
    print("\n" + "=" * 70)
    print("TEST 5: LIST ALL MEMORIES")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store diverse memories
    print("\n5a. Store diverse memories")
    mem.store_memory("favorite language", "Python")
    mem.store_memory("favorite color", "blue")
    mem.store_memory("job title", "Developer")
    print("   [OK] Stored 3 memories")
    
    # Get summary
    print("\n5b. Get memory summary")
    summary = mem.get_memory_summary()
    print(f"\n{summary}")
    
    # Verify summary contains all memories
    print("\n5c. Verify summary content")
    assert "favorite language" in summary.lower()
    assert "Python" in summary
    assert "favorite color" in summary
    assert "blue" in summary
    assert "job title" in summary
    assert "Developer" in summary
    print("   [OK] Summary contains all memories")
    
    # Test with no memories
    print("\n5d. Test with empty memory")
    reset_memory()
    mem2 = Memory()
    empty_summary = mem2.get_memory_summary()
    assert "don't have any memories" in empty_summary
    print(f"   [OK] Empty summary: {empty_summary}")
    
    print("\n[OK] TEST 5 PASSED")

def test_clear_with_confirmation():
    """Test clear all with confirmation flow."""
    print("\n" + "=" * 70)
    print("TEST 6: CLEAR ALL WITH CONFIRMATION")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store memories
    print("\n6a. Store memories")
    mem.store_memory("favorite language", "Python")
    mem.store_memory("favorite color", "blue")
    print("   [OK] Stored 2 memories")
    
    # Request clear (should ask for confirmation)
    print("\n6b. Request clear - should ask for confirmation")
    assert not mem.has_pending_clear()
    mem.request_clear_confirmation()
    assert mem.has_pending_clear()
    print("   [OK] Confirmation requested, pending_clear=True")
    
    # Cancel the clear
    print("\n6c. Cancel the clear")
    mem.cancel_clear()
    assert not mem.has_pending_clear()
    print("   [OK] Clear cancelled, pending_clear=False")
    
    # Verify memories still exist
    print("\n6d. Verify memories still exist")
    lang = mem.recall("favorite language")
    color = mem.recall("favorite color")
    assert lang == "Python"
    assert color == "blue"
    print("   [OK] Memories preserved: language=Python, color=blue")
    
    # Request and confirm clear
    print("\n6e. Request and confirm clear")
    mem.request_clear_confirmation()
    assert mem.has_pending_clear()
    mem.confirm_clear()
    assert not mem.has_pending_clear()
    print("   [OK] Clear confirmed")
    
    # Verify all memories are gone
    print("\n6f. Verify all memories are cleared")
    summary = mem.get_memory_summary()
    assert "don't have any memories" in summary
    assert mem.recall("favorite language") is None
    assert mem.recall("favorite color") is None
    print("   [OK] All memories cleared")
    
    print("\n[OK] TEST 6 PASSED")

def test_search_memory():
    """Test memory search functionality."""
    print("\n" + "=" * 70)
    print("TEST 7: SEARCH MEMORY")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Store memories
    print("\n7a. Store memories")
    mem.store_memory("favorite language", "Python")
    mem.store_memory("favorite color", "blue")
    mem.store_memory("editor", "VS Code")
    print("   [OK] Stored 3 memories")
    
    # Search for 'favorite'
    print("\n7b. Search for 'favorite'")
    results = mem.search_memory("favorite")
    print(f"   Found {len(results)} results")
    assert len(results) == 2
    print("   [OK] Found 2 memories containing 'favorite'")
    
    # Search for 'language'
    print("\n7c. Search for 'language'")
    results = mem.search_memory("language")
    assert len(results) == 1
    assert results[0].get("value") == "Python"
    print("   [OK] Found 'favorite language = Python'")
    
    # Search for 'code'
    print("\n7d. Search for 'code' (in value)")
    results = mem.search_memory("code")
    assert len(results) == 1
    assert results[0].get("value") == "VS Code"
    print("   [OK] Found 'editor = VS Code'")
    
    # Search for non-existent
    print("\n7e. Search for non-existent")
    results = mem.search_memory("nonexistent")
    assert len(results) == 0
    print("   [OK] No results for non-existent search")
    
    print("\n[OK] TEST 7 PASSED")

def test_persistence():
    """Test that memories persist across instances."""
    print("\n" + "=" * 70)
    print("TEST 8: PERSISTENCE ACROSS RESTARTS")
    print("=" * 70)
    
    reset_memory()
    
    # Create instance and store memory
    print("\n8a. Create Memory instance and store 'favorite language = Python'")
    mem1 = Memory()
    mem1.store_memory("favorite language", "Python")
    print("   [OK] Memory stored and file saved")
    
    # Create new instance (simulating restart)
    print("\n8b. Create new Memory instance (simulating restart)")
    mem2 = Memory()
    
    # Verify memory persisted
    print("\n8c. Verify memory persisted")
    value = mem2.recall("favorite language")
    assert value == "Python", f"Expected 'Python', got '{value}'"
    print(f"   [OK] Memory persisted: favorite language = {value}")
    
    # Verify structured data persisted
    print("\n8d. Verify structured data persisted")
    assert len(mem2.structured_data) > 0
    found = False
    for m in mem2.structured_data:
        if m.get("key", "").lower() == "favorite language":
            assert m.get("value") == "Python"
            found = True
            break
    assert found
    print("   [OK] Structured data persisted correctly")
    
    print("\n[OK] TEST 8 PASSED")

def test_backward_compatibility():
    """Test backward compatibility with existing API."""
    print("\n" + "=" * 70)
    print("TEST 9: BACKWARD COMPATIBILITY")
    print("=" * 70)
    
    reset_memory()
    mem = Memory()
    
    # Test remember() method
    print("\n9a. Test remember() method (old API)")
    mem.remember("name", "Anuraag")
    print("   [OK] remember() works")
    
    # Test recall() method
    print("\n9b. Test recall() method (old API)")
    value = mem.recall("name")
    assert value == "Anuraag"
    print(f"   [OK] recall() works: {value}")
    
    # Test all() method
    print("\n9c. Test all() method (old API)")
    all_mems = mem.all()
    assert "name" in all_mems
    assert all_mems["name"] == "Anuraag"
    print(f"   [OK] all() works: {all_mems}")
    
    # Test all_memory() alias
    print("\n9d. Test all_memory() alias (from test_memory.py)")
    all_mems2 = mem.all_memory()
    assert all_mems2 == all_mems
    print(f"   [OK] all_memory() works (alias)")
    
    # Test forget() method
    print("\n9e. Test forget() method (old API)")
    mem.forget("name")
    value = mem.recall("name")
    assert value is None
    print("   [OK] forget() works")
    
    # Test clear() method
    print("\n9f. Test clear() method (old API)")
    mem.remember("test1", "value1")
    mem.remember("test2", "value2")
    mem.clear()
    assert mem.recall("test1") is None
    assert mem.recall("test2") is None
    print("   [OK] clear() works")
    
    # Test save() method
    print("\n9g. Test save() method (old API)")
    mem.remember("test", "value")
    mem.save()
    print("   [OK] save() works")
    
    print("\n[OK] TEST 9 PASSED")

def test_error_handling():
    """Test error handling for edge cases."""
    print("\n" + "=" * 70)
    print("TEST 10: ERROR HANDLING")
    print("=" * 70)
    
    # Test empty memory file
    print("\n10a. Test empty memory file")
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    with open(MEMORY_FILE, "w") as f:
        f.write("")
    mem = Memory()
    assert mem.recall("test") is None
    print("   [OK] Handled empty file gracefully")
    
    # Test corrupted JSON
    print("\n10b. Test corrupted JSON file")
    with open(MEMORY_FILE, "w") as f:
        f.write("{invalid json}")
    mem2 = Memory()
    assert mem2.recall("test") is None
    print("   [OK] Handled corrupted file gracefully")
    
    # Test missing file
    print("\n10c. Test missing file")
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    mem3 = Memory()
    mem3.store_memory("test", "value")
    assert mem3.recall("test") == "value"
    assert os.path.exists(MEMORY_FILE)
    print("   [OK] Created missing file and stored memory")
    
    print("\n[OK] TEST 10 PASSED")

def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("MEMORY 2.0 - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    original_data = None
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            original_data = f.read()
    
    try:
        test_basic_operations()
        test_update_capability()
        test_categorization()
        test_forget_memory()
        test_list_all_memories()
        test_clear_with_confirmation()
        test_search_memory()
        test_persistence()
        test_backward_compatibility()
        test_error_handling()
        
        print("\n" + "=" * 70)
        print("ALL TESTS PASSED [OK]")
        print("=" * 70)
        
    except AssertionError as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n[FAIL] UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Restore original user memory file if it existed
        if original_data is not None:
            os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                f.write(original_data)
        elif os.path.exists(MEMORY_FILE):
            os.remove(MEMORY_FILE)
    
    return True

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
