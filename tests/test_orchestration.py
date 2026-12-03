from agent_core.orchestration import AgentTask, SequentialOrchestrator


def test_sequential_orchestration_passes_context():
    seen = []
    def first(prompt):
        seen.append(prompt)
        return "research complete"
    def second(prompt):
        seen.append(prompt)
        return "review complete"

    flow = SequentialOrchestrator({"research": first, "review": second})
    result = flow.run([
        AgentTask("research", "Research"),
        AgentTask("review", "Review"),
    ], "Initial context")

    assert [item.agent_name for item in result] == ["research", "review"]
    assert "research complete" in seen[1]


def test_unknown_specialist_is_rejected():
    import pytest
    flow = SequentialOrchestrator({"research": lambda prompt: "ok"})
    with pytest.raises(KeyError):
        flow.run([AgentTask("writer", "Write")])
