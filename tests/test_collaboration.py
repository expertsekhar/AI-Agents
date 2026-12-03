import json

import pytest

from agent_core.collaboration import (
    LLMSupervisorTeam,
    LLMTextSpecialist,
    SupervisorPlanner,
)


class QueueProvider:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def complete(self, messages):
        self.calls.append(messages)
        return self.responses.pop(0)


def test_supervisor_delegates_to_registered_specialists():
    provider = QueueProvider([
        json.dumps({"tasks": [
            {"specialist": "researcher", "instruction": "Identify key requirements."},
            {"specialist": "reviewer", "instruction": "Review the findings."},
        ]}),
        "Requirements identified.",
        "Review completed.",
    ])
    team = LLMSupervisorTeam(
        SupervisorPlanner(provider, max_tasks=3),
        {
            "researcher": LLMTextSpecialist("researcher", "Research analyst", provider),
            "reviewer": LLMTextSpecialist("reviewer", "Risk reviewer", provider),
        },
        max_context_chars=500,
    )
    result = team.run("Design an enterprise assistant", "Initial facts")
    assert result.status == "completed"
    assert result.tasks_completed == 2
    assert [item.specialist for item in result.results] == ["researcher", "reviewer"]
    assert "Requirements identified." in result.final_context


def test_supervisor_rejects_unknown_specialist():
    provider = QueueProvider([
        '{"tasks":[{"specialist":"intruder","instruction":"Do something"}]}'
    ])
    planner = SupervisorPlanner(provider)
    with pytest.raises(ValueError, match="Unknown specialist"):
        planner.plan("Objective", ["researcher"])


def test_supervisor_rejects_oversized_plan():
    provider = QueueProvider([
        '{"tasks":[{"specialist":"a","instruction":"1"},{"specialist":"a","instruction":"2"}]}'
    ])
    planner = SupervisorPlanner(provider, max_tasks=1)
    with pytest.raises(ValueError, match="oversized"):
        planner.plan("Objective", ["a"])


def test_supervisor_rejects_invalid_json():
    planner = SupervisorPlanner(QueueProvider(["not-json"]))
    with pytest.raises(ValueError, match="valid JSON"):
        planner.plan("Objective", ["a"])


def test_context_is_bounded():
    provider = QueueProvider([
        '{"tasks":[{"specialist":"a","instruction":"Summarize"}]}',
        "x" * 50,
    ])
    team = LLMSupervisorTeam(
        SupervisorPlanner(provider),
        {"a": LLMTextSpecialist("a", "Summarizer", provider)},
        max_context_chars=20,
    )
    result = team.run("Objective", "y" * 50)
    assert len(result.final_context) <= 20
