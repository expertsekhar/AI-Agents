"""Bounded in-memory conversation history."""

from collections import deque
from dataclasses import dataclass
from typing import Deque


@dataclass(frozen=True)
class MemoryEntry:
    role: str
    content: str


class ConversationMemory:
    """A small bounded buffer; not a persistent or secure data store."""

    def __init__(self, max_messages: int = 20) -> None:
        if max_messages < 1:
            raise ValueError("max_messages must be at least 1")
        self._entries: Deque[MemoryEntry] = deque(maxlen=max_messages)

    def add(self, role: str, content: str) -> None:
        if not role.strip() or not content.strip():
            raise ValueError("role and content must be non-empty")
        self._entries.append(MemoryEntry(role=role, content=content))

    def get(self) -> list[MemoryEntry]:
        return list(self._entries)

    def clear(self) -> None:
        self._entries.clear()
