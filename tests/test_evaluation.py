from agent_core import Agent, ToolRegistry
from agent_core.evaluation import EvaluationCase, evaluate


class FixedPlanner:
    def next_action(self, messages, available_tools):
        return {"type": "final", "content": "The answer is 42."}


def factory():
    return Agent(FixedPlanner(), ToolRegistry())


def test_evaluation_reports_pass_and_fail():
    report = evaluate(factory, [
        EvaluationCase("match", "question", expected_substring="42"),
        EvaluationCase("miss", "question", expected_substring="not present"),
    ])
    assert report.total == 2
    assert report.passed == 1
    assert report.failed == 1
    assert report.pass_rate == 0.5
