"""Enterprise-oriented execution controls for specialist workflows.

Parallel work is bounded by a worker limit and overall deadline. Python threads
cannot forcibly stop a running provider call; provider-level timeouts are still
required for hard cancellation.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass
from time import monotonic
from typing import Callable

from .approval import ApprovalDecision
from .observability import EventSink, record_event


@dataclass(frozen=True)
class WorkItem:
    name: str
    instruction: str


@dataclass(frozen=True)
class WorkResult:
    name: str
    status: str
    output: str = ""
    attempts: int = 0
    error: str = ""


@dataclass(frozen=True)
class WorkflowResult:
    status: str
    results: tuple[WorkResult, ...]
    elapsed_seconds: float


class ParallelSpecialistRuntime:
    """Execute independent specialists concurrently with explicit policy bounds."""

    def __init__(
        self,
        specialists: dict[str, Callable[[str, str], str]],
        max_workers: int = 3,
        max_retries: int = 1,
        timeout_seconds: float = 60.0,
        protected_specialists: set[str] | None = None,
        approval_callback: Callable[[WorkItem], ApprovalDecision] | None = None,
        event_sink: EventSink | None = None,
    ) -> None:
        if not specialists:
            raise ValueError("At least one specialist is required.")
        if max_workers < 1 or max_retries < 0 or timeout_seconds <= 0:
            raise ValueError("Invalid worker, retry, or timeout configuration.")
        if protected_specialists and approval_callback is None:
            raise ValueError("Protected specialists require an approval callback.")
        unknown = (protected_specialists or set()) - set(specialists)
        if unknown:
            raise ValueError(f"Unknown protected specialists: {sorted(unknown)}")
        self.specialists = dict(specialists)
        self.max_workers = max_workers
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self.protected = set(protected_specialists or set())
        self.approval_callback = approval_callback
        self.event_sink = event_sink

    def _emit(self, name: str, **attributes: object) -> None:
        if self.event_sink is not None:
            record_event(self.event_sink, name, **attributes)

    def _run_one(self, item: WorkItem, context: str) -> WorkResult:
        if item.name not in self.specialists:
            return WorkResult(item.name, "rejected", error="Unknown specialist")
        if item.name in self.protected:
            decision = self.approval_callback(item)  # type: ignore[misc]
            self._emit("approval_decision", specialist=item.name, decision=decision.value)
            if decision is not ApprovalDecision.APPROVED:
                return WorkResult(item.name, "approval_" + decision.value)
        worker = self.specialists[item.name]
        for attempt in range(1, self.max_retries + 2):
            self._emit("specialist_started", specialist=item.name, attempt=attempt)
            try:
                output = worker(item.instruction, context)
                if not isinstance(output, str) or not output.strip():
                    raise ValueError("Specialist returned empty output")
                self._emit("specialist_completed", specialist=item.name, attempt=attempt)
                return WorkResult(item.name, "completed", output.strip(), attempt)
            except Exception as exc:
                self._emit("specialist_failed", specialist=item.name, attempt=attempt,
                           error_type=type(exc).__name__)
                if attempt > self.max_retries:
                    return WorkResult(item.name, "failed", attempts=attempt,
                                      error=type(exc).__name__)
        return WorkResult(item.name, "failed", error="Retry budget exhausted")

    def run(self, items: list[WorkItem], context: str = "") -> WorkflowResult:
        if not items:
            raise ValueError("At least one work item is required.")
        if len({item.name for item in items}) != len(items):
            raise ValueError("Work item specialist names must be unique.")
        started = monotonic()
        executor = ThreadPoolExecutor(max_workers=self.max_workers)
        futures = {
            executor.submit(self._run_one, item, context): item for item in items
        }
        done, pending = wait(futures, timeout=self.timeout_seconds)
        results_by_name = {futures[f].name: f.result() for f in done}
        for future in pending:
            item = futures[future]
            future.cancel()
            results_by_name[item.name] = WorkResult(
                item.name, "timed_out", error="Overall workflow deadline exceeded"
            )
            self._emit("specialist_timed_out", specialist=item.name)
        executor.shutdown(wait=False, cancel_futures=True)
        ordered = tuple(results_by_name[item.name] for item in items)
        status = "completed" if all(r.status == "completed" for r in ordered) else "partial"
        elapsed = monotonic() - started
        self._emit("workflow_finished", status=status, item_count=len(items))
        return WorkflowResult(status, ordered, elapsed)
