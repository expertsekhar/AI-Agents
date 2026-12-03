from agent_core import Agent, ToolRegistry


class FinalPlanner:
    def next_action(self, messages, available_tools):
        return {"type": "final", "content": "Hello from the test agent."}


class EndlessToolPlanner:
    def next_action(self, messages, available_tools):
        return {"type": "tool", "name": "unknown", "arguments": {}}


def test_agent_returns_final_answer():
    result = Agent(FinalPlanner(), ToolRegistry()).run("Say hello")
    assert result.status == "completed"
    assert result.final_message == "Hello from the test agent."
    assert result.steps == 1


def test_agent_respects_step_budget():
    result = Agent(EndlessToolPlanner(), ToolRegistry(), max_steps=2).run("Continue")
    assert result.status == "step_limit"
    assert result.steps == 2
