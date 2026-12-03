from agent_core.memory import ConversationMemory


def test_memory_is_bounded():
    memory = ConversationMemory(max_messages=2)
    memory.add("user", "one")
    memory.add("assistant", "two")
    memory.add("user", "three")
    assert [item.content for item in memory.get()] == ["two", "three"]


def test_memory_clear():
    memory = ConversationMemory()
    memory.add("user", "hello")
    memory.clear()
    assert memory.get() == []
