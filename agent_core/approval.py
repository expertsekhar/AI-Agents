"""Small, provider-neutral human approval primitives for sensitive tool actions.

This module is intentionally independent of the agent loop so applications can
place an approval boundary around any side-effecting operation.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable


class ApprovalDecision(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING = "pending"


@dataclass(frozen=True)
class ApprovalRequest:
    request_id: str
    tool_name: str
    arguments: dict[str, Any]
    reason: str


@dataclass(frozen=True)
class ApprovalResult:
    decision: ApprovalDecision
    request: ApprovalRequest
    output: Any = None


class ToolApprovalGate:
    """Require explicit approval for selected tools before executing them.

    The caller supplies a decision callback. A production application should
    persist requests, authenticate approvers, and enforce expiry and audit rules.
    """

    def __init__(
        self,
        protected_tools: set[str],
        decision_provider: Callable[[ApprovalRequest], ApprovalDecision],
    ) -> None:
        self.protected_tools = set(protected_tools)
        self.decision_provider = decision_provider

    def execute(
        self,
        request: ApprovalRequest,
        operation: Callable[..., Any],
    ) -> ApprovalResult:
        if request.tool_name not in self.protected_tools:
            return ApprovalResult(
                ApprovalDecision.APPROVED, request, operation(**request.arguments)
            )

        decision = self.decision_provider(request)
        if not isinstance(decision, ApprovalDecision):
            raise TypeError("decision_provider must return an ApprovalDecision")
        if decision is not ApprovalDecision.APPROVED:
            return ApprovalResult(decision, request)
        return ApprovalResult(
            decision, request, operation(**request.arguments)
        )
