"""Minimal multi-agent orchestration patterns."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class AgentTask:
    name: str
    instruction: str


@dataclass(frozen=True)
class AgentOutput:
    agent_name: str
    result: str


class SequentialOrchestrator:
    """Runs explicitly supplied specialist functions in a fixed sequence."""

    def __init__(self, specialists: dict[str, Callable[[str], str]]) -> None:
        if not specialists:
            raise ValueError("At least one specialist is required")
        self.specialists = specialists

    def run(self, tasks: list[AgentTask], initial_context: str = "") -> list[AgentOutput]:
        context = initial_context
        outputs: list[AgentOutput] = []
        for task in tasks:
            if task.name not in self.specialists:
                raise KeyError(f"Unknown specialist: {task.name}")
            result = self.specialists[task.name](f"{task.instruction}\n\nContext:\n{context}")
            output = AgentOutput(agent_name=task.name, result=result)
            outputs.append(output)
            context += f"\n\n[{task.name}]\n{result}"
        return outputs
