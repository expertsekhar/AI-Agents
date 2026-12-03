"""A lightweight, deterministic evaluation harness for agent examples."""
from dataclasses import dataclass
from typing import Callable, Iterable

from .agent import Agent, AgentResult


@dataclass(frozen=True)
class EvaluationCase:
    name: str
    prompt: str
    expected_status: str = "completed"
    expected_substring: str | None = None


@dataclass(frozen=True)
class CaseResult:
    name: str
    passed: bool
    actual_status: str
    reason: str


@dataclass(frozen=True)
class EvaluationReport:
    total: int
    passed: int
    failed: int
    cases: tuple[CaseResult, ...]

    @property
    def pass_rate(self) -> float:
        return self.passed / self.total if self.total else 0.0


def evaluate(
    agent_factory: Callable[[], Agent],
    cases: Iterable[EvaluationCase],
) -> EvaluationReport:
    """Run each case with a fresh agent and compare observable outcomes."""
    results: list[CaseResult] = []
    for case in cases:
        result: AgentResult = agent_factory().run(case.prompt)
        status_ok = result.status == case.expected_status
        content_ok = (
            case.expected_substring is None
            or case.expected_substring.casefold() in result.final_message.casefold()
        )
        passed = status_ok and content_ok
        reason = "passed" if passed else (
            f"expected status={case.expected_status!r}, got {result.status!r}"
            if not status_ok
            else f"expected answer to contain {case.expected_substring!r}"
        )
        results.append(CaseResult(case.name, passed, result.status, reason))
    passed_count = sum(item.passed for item in results)
    return EvaluationReport(
        total=len(results),
        passed=passed_count,
        failed=len(results) - passed_count,
        cases=tuple(results),
    )
