import pytest

from agent_core.approval import (
    ApprovalDecision,
    ApprovalRequest,
    ToolApprovalGate,
)


def request():
    return ApprovalRequest("req-1", "send_email", {"to": "test@example.com"}, "External send")


def test_protected_tool_executes_after_approval():
    gate = ToolApprovalGate({"send_email"}, lambda _: ApprovalDecision.APPROVED)
    result = gate.execute(request(), lambda to: f"sent to {to}")
    assert result.decision is ApprovalDecision.APPROVED
    assert result.output == "sent to test@example.com"


@pytest.mark.parametrize("decision", [ApprovalDecision.REJECTED, ApprovalDecision.PENDING])
def test_protected_tool_does_not_execute_without_approval(decision):
    called = []
    gate = ToolApprovalGate({"send_email"}, lambda _: decision)
    result = gate.execute(request(), lambda **kwargs: called.append(kwargs))
    assert result.decision is decision
    assert result.output is None
    assert called == []


def test_unprotected_tool_runs_without_prompting():
    gate = ToolApprovalGate({"send_email"}, lambda _: ApprovalDecision.REJECTED)
    result = gate.execute(
        ApprovalRequest("req-2", "get_weather", {}, "Read-only"),
        lambda: "sunny",
    )
    assert result.output == "sunny"
