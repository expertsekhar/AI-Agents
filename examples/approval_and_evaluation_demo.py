"""Run with: python -m examples.approval_and_evaluation_demo"""
from agent_core import Agent, ToolRegistry
from agent_core.approval import (
    ApprovalDecision,
    ApprovalRequest,
    ToolApprovalGate,
)
from agent_core.evaluation import EvaluationCase, evaluate
from agent_core.observability import InMemoryEventSink, record_event


class DemoPlanner:
    def next_action(self, messages, available_tools):
        return {"type": "final", "content": "A bounded agent completed the task."}


def make_agent():
    return Agent(DemoPlanner(), ToolRegistry(), max_steps=3)


def main():
    gate = ToolApprovalGate(
        {"publish_report"},
        lambda request: (
            print(f"Approval requested: {request.reason}") or ApprovalDecision.APPROVED
        ),
    )
    request = ApprovalRequest(
        "demo-001", "publish_report", {"report_id": "R-17"}, "Publish externally"
    )
    result = gate.execute(request, lambda report_id: f"Published {report_id}")
    print("Approval result:", result.output)

    report = evaluate(make_agent, [
        EvaluationCase("completion", "Complete the demo", expected_substring="completed")
    ])
    print(f"Evaluation: {report.passed}/{report.total} passed ({report.pass_rate:.0%})")

    sink = InMemoryEventSink()
    record_event(sink, "evaluation.finished", passed=report.passed, total=report.total)
    print("Trace events:", [event.name for event in sink.events])


if __name__ == "__main__":
    main()
