# Enterprise Agent Runtime Lab

This module demonstrates bounded parallel execution of independent specialists.

## Run

    pytest tests/test_runtime.py
    python -m examples.enterprise_workflow_demo

## Controls

- Worker concurrency is capped by max_workers.
- A workflow-level deadline bounds how long the caller waits.
- Failed specialists can be retried within a fixed retry budget.
- Selected specialists can require an explicit approval callback.
- Structured lifecycle events can be sent to an application-owned EventSink.
- Results preserve the original work-item order.

## Important timeout limitation

Python cannot safely terminate a thread while it is executing. When the overall deadline expires, pending futures are cancelled where possible and the caller receives a timed_out result. A provider call already running in a thread may continue in the background. Configure provider/network timeouts as well; use process isolation or a durable task queue when hard cancellation is required.

## Production considerations

This is a teaching runtime, not a complete distributed agent platform. Add authenticated approver identity, durable approval records, tenant isolation, rate and token budgets, idempotency keys, distributed tracing, secret redaction, model-call timeouts, and durable queue semantics before production use. Only parallelize tasks that are independent; use explicit dependency graphs for dependent work.
