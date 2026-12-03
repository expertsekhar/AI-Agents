"""Offline demonstration of parallel specialist execution and approval gates."""
from agent_core.approval import ApprovalDecision
from agent_core.observability import InMemoryEventSink
from agent_core.runtime import ParallelSpecialistRuntime, WorkItem


def research(instruction: str, context: str) -> str:
    return "Found three business requirements and two data sources."


def architecture(instruction: str, context: str) -> str:
    return "Recommend a modular service with identity-aware retrieval."


def governance(instruction: str, context: str) -> str:
    return "Require data classification, audit logs, and human approval for exports."


def main() -> None:
    events = InMemoryEventSink()
    runtime = ParallelSpecialistRuntime(
        {
            "research": research,
            "architecture": architecture,
            "governance": governance,
        },
        max_workers=3,
        max_retries=1,
        timeout_seconds=15,
        protected_specialists={"governance"},
        approval_callback=lambda item: ApprovalDecision.APPROVED,
        event_sink=events,
    )
    result = runtime.run(
        [
            WorkItem("research", "Identify policy assistant requirements."),
            WorkItem("architecture", "Propose a secure target architecture."),
            WorkItem("governance", "Review privacy and control requirements."),
        ],
        context="Enterprise internal policy assistant; confidential documents.",
    )
    print("Workflow:", result.status)
    for item in result.results:
        print(f"\n## {item.name} [{item.status}]\n{item.output}")
    print(f"\nTrace events: {len(events.events)}")


if __name__ == "__main__":
    main()
