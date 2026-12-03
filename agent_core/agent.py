"""A deterministic, bounded agent loop independent of any LLM provider."""

from dataclasses import dataclass, field
from typing import Any, Protocol

from .memory import ConversationMemory
from .tools import ToolRegistry


@dataclass(frozen=True)
class Message:
    role: str
    content: str


@dataclass
class AgentResult:
    status: str
    final_message: str
    steps: int
    trace: list[str] = field(default_factory=list)


class Planner(Protocol):
    def next_action(self, messages: list[Message], available_tools: list[str]) -> dict[str, Any]:
        """Return either {'type': 'final', 'content': ...} or a tool action."""


class Agent:
    """Runs planner-selected actions with a strict maximum step budget."""

    def __init__(
        self,
        planner: Planner,
        tools: ToolRegistry,
        memory: ConversationMemory | None = None,
        max_steps: int = 5,
    ) -> None:
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")
        self.planner = planner
        self.tools = tools
        self.memory = memory or ConversationMemory()
        self.max_steps = max_steps

    def run(self, user_input: str) -> AgentResult:
        if not user_input.strip():
            raise ValueError("user_input must be non-empty")
        messages = [Message(role=e.role, content=e.content) for e in self.memory.get()]
        messages.append(Message(role="user", content=user_input))
        trace: list[str] = []

        for step in range(1, self.max_steps + 1):
            action = self.planner.next_action(messages, self.tools.names())
            action_type = action.get("type")
            if action_type == "final":
                answer = str(action.get("content", ""))
                self.memory.add("user", user_input)
                self.memory.add("assistant", answer)
                return AgentResult("completed", answer, step, trace)
            if action_type != "tool":
                return AgentResult("invalid_action", "Planner returned an unsupported action.", step, trace)

            name = str(action.get("name", ""))
            arguments = action.get("arguments", {})
            if not isinstance(arguments, dict):
                return AgentResult("invalid_arguments", "Tool arguments must be an object.", step, trace)
            try:
                result = self.tools.execute(name, arguments)
            except Exception as exc:
                result = {"error": type(exc).__name__, "message": str(exc)}
            trace.append(f"{name}: {result}")
            messages.append(Message(role="tool", content=f"{name} returned: {result}"))

        return AgentResult("step_limit", "Stopped because the maximum step budget was reached.", self.max_steps, trace)
