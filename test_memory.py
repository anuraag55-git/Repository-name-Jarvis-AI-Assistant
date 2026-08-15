from memory import Memory

memory = Memory()

memory.remember("name", "Anuraag")

memory.remember("college", "CSE")

memory.remember("favorite_game", "Fortnite")

print(memory.recall("name"))

print(memory.recall("college"))

print(memory.recall("favorite_game"))

print(memory.all_memory())