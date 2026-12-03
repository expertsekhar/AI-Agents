import time

from agent_core.approval import ApprovalDecision
from agent_core.observability import InMemoryEventSink
from agent_core.runtime import ParallelSpecialistRuntime, WorkItem


def test_parallel_runtime_completes_and_traces():
    sink = InMemoryEventSink()
    runtime = ParallelSpecialistRuntime(
        {"one": lambda instruction, context: "one done",
         "two": lambda instruction, context: "two done"},
        max_workers=2, event_sink=sink,
    )
    result = runtime.run([WorkItem("one", "task 1"), WorkItem("two", "task 2")])
    assert result.status == "completed"
    assert [r.output for r in result.results] == ["one done", "two done"]
    assert any(e.name == "workflow_finished" for e in sink.events)


def test_runtime_retries_transient_failure():
    calls = {"count": 0}
    def flaky(instruction, context):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("temporary")
        return "recovered"
    runtime = ParallelSpecialistRuntime({"worker": flaky}, max_retries=1)
    result = runtime.run([WorkItem("worker", "do work")])
    assert result.results[0].status == "completed"
    assert result.results[0].attempts == 2


def test_protected_specialist_requires_approval():
    runtime = ParallelSpecialistRuntime(
        {"writer": lambda instruction, context: "published"},
        protected_specialists={"writer"},
        approval_callback=lambda item: ApprovalDecision.REJECTED,
    )
    result = runtime.run([WorkItem("writer", "publish externally")])
    assert result.results[0].status == "approval_rejected"
    assert result.results[0].output == ""


def test_timeout_returns_partial_result():
    runtime = ParallelSpecialistRuntime(
        {"slow": lambda instruction, context: (time.sleep(0.15) or "late")},
        timeout_seconds=0.02,
    )
    result = runtime.run([WorkItem("slow", "slow task")])
    assert result.status == "partial"
    assert result.results[0].status == "timed_out"
