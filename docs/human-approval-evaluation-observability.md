# Human Approval, Evaluation and Observability Lab

This lab adds three practical controls to the repository.

## 1. Human-in-the-loop approval

```python
from agent_core.approval import (
    ApprovalDecision, ApprovalRequest, ToolApprovalGate,
)

gate = ToolApprovalGate(
    protected_tools={"send_email", "publish_report"},
    decision_provider=lambda request: ApprovalDecision.APPROVED,
)
request = ApprovalRequest(
    request_id="req-001",
    tool_name="publish_report",
    arguments={"report_id": "R-17"},
    reason="External publication",
)
result = gate.execute(request, lambda report_id: f"Published {report_id}")
```

Only explicitly protected tools require approval. A rejected or pending decision prevents the operation from running. The sample callback is synchronous and illustrative; a real system should persist requests and provide an authenticated approval interface.

## 2. Evaluation

Use `agent_core.evaluation.evaluate` with a factory that creates a fresh agent for each case. Cases can check expected status and a required answer substring. This is a starter regression harness, not a substitute for model-based scoring, adversarial tests, or human review.

Run:
```bash
pytest tests/test_approval.py tests/test_evaluation.py
```

## 3. Observability

`InMemoryEventSink` captures structured events for tests and local demonstrations. An application can implement the `EventSink` protocol to export events to its approved telemetry platform.

Do not record API keys, raw prompts, personal data, confidential documents, or unrestricted tool arguments. Define retention, access, redaction, and sampling rules before production use.

## Production hardening checklist

- Authenticate approvers and authorize them by role and resource.
- Bind approvals to immutable action arguments and expire stale requests.
- Record who approved or rejected an action and when.
- Add idempotency keys for retried side effects.
- Evaluate quality, safety, latency, cost, and tool correctness across representative datasets.
- Trace tool calls with correlation IDs while minimizing sensitive data.
- Add durable storage, alerting, dashboards, and retention controls.
