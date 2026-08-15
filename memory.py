import json
import os
import re
from datetime import datetime


# Patterns that must never be stored in user memory
_SENSITIVE_PATTERNS = [
    re.compile(r"\b(password|passwd|pwd)\b", re.I),
    re.compile(r"\b(api[_-]?key|apikey|secret[_-]?key)\b", re.I),
    re.compile(r"\b(oauth|access[_-]?token|refresh[_-]?token|bearer)\b", re.I),
    re.compile(r"\b(private[_-]?key|ssh[_-]?key)\b", re.I),
    re.compile(r"\bgsk_[a-zA-Z0-9]{20,}\b"),
    re.compile(r"\bsk-[a-zA-Z0-9]{20,}\b"),
    re.compile(r"\b(bank|banking|credit card|debit card|cvv|pin number)\b", re.I),
]


def is_sensitive(text: str) -> bool:
    """Return True if text appears to contain secrets or credentials."""
    if not text:
        return False
    combined = f"{text}"
    return any(p.search(combined) for p in _SENSITIVE_PATTERNS)


class Memory:
    """
    Memory 2.0: Persistent, structured memory system for Jarvis.
    
    Stores user-provided information in categories with support for:
    - Structured memory with categories
    - Update capability (avoids duplicates)
    - Forget individual memories
    - Clear all with state tracking
    - List all memories
    - Natural language search and recall
    - Backward compatibility with existing API
    """

    def __init__(self, file_path=None):
        if file_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.file = os.path.join(base_dir, "data", "memory.json")
        else:
            self.file = file_path
        self.data = {}  # New format: flat key-value for backward compat
        self.structured_data = []  # New format: list of memory objects
        self.clear_confirmation_pending = False
        
        self._load()

    def _load(self):
        """Load memory from file with error handling."""
        if not os.path.exists(self.file):
            self.data = {}
            self.structured_data = []
            return

        try:
            with open(self.file, "r", encoding="utf-8") as f:
                content = f.read()
                if not content.strip():
                    self.data = {}
                    self.structured_data = []
                    return

                file_data = json.loads(content)
                
                # Support both old flat format and new structured format
                if isinstance(file_data, dict) and "structured" in file_data:
                    # New format with structured data
                    self.structured_data = file_data.get("structured", [])
                    self.data = file_data.get("flat", {})
                elif isinstance(file_data, dict):
                    # Old format - flat dict
                    self.data = file_data
                    self.structured_data = []
                    # Auto-populate structured_data for backward compatibility migration
                    for k, v in self.data.items():
                        self._add_structured_memory(k, v)
                else:
                    self.data = {}
                    self.structured_data = []
                    
        except json.JSONDecodeError:
            # Corrupted file - recover with empty data
            print(f"Warning: {self.file} corrupted, starting fresh")
            self.data = {}
            self.structured_data = []
        except Exception as e:
            print(f"Warning: Error loading memory: {e}")
            self.data = {}
            self.structured_data = []

    def _save(self):
        """Save memory to file with both formats for compatibility."""
        try:
            folder = os.path.dirname(self.file)
            if folder and not os.path.exists(folder):
                os.makedirs(folder, exist_ok=True)
            output = {
                "flat": self.data,
                "structured": self.structured_data
            }
            with open(self.file, "w", encoding="utf-8") as f:
                json.dump(output, f, indent=4)
        except Exception as e:
            print(f"Warning: Error saving memory: {e}")

    # ============================================================
    # BACKWARD COMPATIBILITY - Existing API
    # ============================================================

    def remember(self, key, value):
        """Store a memory (backward compatible)."""
        if is_sensitive(key) or is_sensitive(value):
            print("Memory: refused to store sensitive information")
            return False
        key_lower = key.lower()
        self.data[key_lower] = value
        
        # Also add to structured data
        self._add_structured_memory(key, value)
        self._save()
        return True

    def recall(self, key):
        """Retrieve a memory (backward compatible)."""
        return self.data.get(key.lower())

    def forget(self, key):
        """Delete a memory (backward compatible)."""
        key_lower = key.lower()
        if key_lower in self.data:
            del self.data[key_lower]
            # Also remove from structured
            self.structured_data = [
                m for m in self.structured_data 
                if m.get("key", "").lower() != key_lower
            ]
            self._save()

    def clear(self):
        """Clear all memories."""
        self.data = {}
        self.structured_data = []
        self.clear_confirmation_pending = False
        self._save()

    def save(self):
        """Save memory to file."""
        self._save()

    def all(self):
        """Get all memories (backward compatible)."""
        return self.data

    def all_memory(self):
        """Alias for all() - used by test_memory.py."""
        return self.all()

    # ============================================================
    # MEMORY 2.0 - STRUCTURED MEMORY
    # ============================================================

    def _categorize_memory(self, key, value):
        """Automatically categorize a memory based on content."""
        key_lower = key.lower()
        
        # Identity (check first - exact match "identity" or specific identity keywords)
        if key_lower == "identity" or "i am " in key_lower or "i'm " in key_lower:
            return "identity"
        
        identity_keywords = ["name", "background"]
        for keyword in identity_keywords:
            if keyword in key_lower and len(keyword) < len(key_lower):
                return "identity"
        
        # Technology-related keywords (more specific)
        tech_keywords = ["language", "code", "editor", "framework", "tool", "library", "database", "server", "system", "programming"]
        
        for keyword in tech_keywords:
            if keyword in key_lower:
                return "technology"
        
        # Work/Project
        work_keywords = ["work", "job", "project", "company", "role", "position", "team", "client"]
        for keyword in work_keywords:
            if keyword in key_lower:
                return "work"
        
        # Study
        study_keywords = ["study", "learning", "course", "school", "college", "university", "major", "subject"]
        for keyword in study_keywords:
            if keyword in key_lower:
                return "study"
        
        # Preferences (catch-all for "favorite" type queries)
        pref_keywords = ["favorite", "like", "prefer", "enjoy", "love", "hate", "dislike"]
        for keyword in pref_keywords:
            if keyword in key_lower:
                return "preferences"
        
        return "general"

    def _add_structured_memory(self, key, value, category=None):
        """Add or update a memory in structured format."""
        if category is None:
            category = self._categorize_memory(key, value)
        
        key_lower = key.lower()
        
        # Check if this memory already exists and update it
        for memory in self.structured_data:
            if memory.get("key", "").lower() == key_lower:
                # Update existing memory
                memory["value"] = value
                memory["category"] = category
                memory["updated_at"] = datetime.now().isoformat()
                return
        
        # Add new memory
        self.structured_data.append({
            "key": key,
            "value": value,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        })

    def store_memory(self, key, value):
        """Store a structured memory."""
        if is_sensitive(key) or is_sensitive(value):
            print("Memory: refused to store sensitive information")
            return False
        key_lower = key.lower()
        self.data[key_lower] = value
        self._add_structured_memory(key, value)
        self._save()
        return True

    def update_memory(self, key, value):
        """Update an existing memory or create it if missing."""
        return self.store_memory(key, value)

    def search_memory(self, query):
        """Search for memories by keyword."""
        query_lower = query.lower()
        results = []
        
        for memory in self.structured_data:
            key = memory.get("key", "").lower()
            value = memory.get("value", "").lower()
            category = memory.get("category", "").lower()
            
            if query_lower in key or query_lower in value or query_lower in category:
                results.append(memory)
        
        return results

    def recall_by_category(self, category_query):
        """Return memories matching a category name or topic."""
        query = category_query.lower().strip()
        category_aliases = {
            "project": "work",
            "projects": "work",
            "work": "work",
            "job": "work",
            "study": "study",
            "school": "study",
            "tech": "technology",
            "technology": "technology",
            "preference": "preferences",
            "preferences": "preferences",
            "favorite": "preferences",
            "identity": "identity",
        }
        target = category_aliases.get(query, query)
        results = [
            m for m in self.structured_data
            if m.get("category", "").lower() == target
            or query in m.get("key", "").lower()
            or query in m.get("value", "").lower()
        ]
        return results

    def format_recall_results(self, results):
        """Format search/category results for voice output."""
        if not results:
            return None
        lines = []
        for memory in results:
            key = memory.get("key", "")
            value = memory.get("value", "")
            lines.append(f"- Your {key} is {value}.")
        return "\n".join(lines)

    def recall_memory(self, key):
        """Recall a specific memory by key."""
        key_lower = key.lower()
        
        # Direct match first
        for memory in self.structured_data:
            if memory.get("key", "").lower() == key_lower:
                return memory
        
        # Fuzzy match on keywords
        results = self.search_memory(key)
        if results:
            return results[0]  # Return best match
        
        return None

    def forget_memory(self, key):
        """Delete a specific memory by key."""
        key_lower = key.lower()
        
        # Remove from both formats
        if key_lower in self.data:
            del self.data[key_lower]
        
        original_count = len(self.structured_data)
        self.structured_data = [
            m for m in self.structured_data 
            if m.get("key", "").lower() != key_lower
        ]
        
        self._save()
        
        # Return True if something was deleted
        return len(self.structured_data) < original_count

    def list_all_memories(self):
        """Get all memories as a formatted list."""
        if not self.structured_data:
            return None
        
        # Group by category
        by_category = {}
        for memory in self.structured_data:
            category = memory.get("category", "general")
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(memory)
        
        return by_category

    def get_memory_summary(self):
        """Get a formatted summary of all memories."""
        all_mems = self.list_all_memories()
        
        if not all_mems:
            return "I don't have any memories yet."
        
        summary_lines = ["I remember:"]
        
        for category in sorted(all_mems.keys()):
            memories = all_mems[category]
            for memory in memories:
                key = memory.get("key", "")
                value = memory.get("value", "")
                summary_lines.append(f"- Your {key} is {value}.")
        
        return "\n".join(summary_lines)

    def request_clear_confirmation(self):
        """Request confirmation before clearing all memories."""
        self.clear_confirmation_pending = True
        return "Are you sure you want to delete all stored memories?"

    def confirm_clear(self):
        """Confirm and execute clear all."""
        if self.clear_confirmation_pending:
            self.clear()
            return True
        return False

    def cancel_clear(self):
        """Cancel the clear confirmation."""
        self.clear_confirmation_pending = False
        return True

    def has_pending_clear(self):
        """Check if clear confirmation is pending."""
        return self.clear_confirmation_pending