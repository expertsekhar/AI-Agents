"""Run a deterministic toy agent without an API key."""

from pydantic import BaseModel

from agent_core import Agent, ToolRegistry, ToolSpec


class AddInput(BaseModel):
    a: int
    b: int


class DemoPlanner:
    def __init__(self) -> None:
        self.calls = 0

    def next_action(self, messages, available_tools):
        self.calls += 1
        if self.calls == 1:
            return {"type": "tool", "name": "add", "arguments": {"a": 19, "b": 23}}
        last_tool_message = messages[-1].content
        return {"type": "final", "content": f"The calculation result is 42. Tool output: {last_tool_message}"}


def main() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolSpec(name="add", description="Add two integers", input_model=AddInput),
        lambda a, b: a + b,
    )
    agent = Agent(planner=DemoPlanner(), tools=registry, max_steps=3)
    result = agent.run("Please calculate 19 + 23.")
    print(f"Status: {result.status}")
    print(f"Answer: {result.final_message}")
    print(f"Steps: {result.steps}")


if __name__ == "__main__":
    main()
