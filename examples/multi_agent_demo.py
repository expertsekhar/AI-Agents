"""A deterministic sequential multi-specialist demonstration."""

from agent_core.orchestration import AgentTask, SequentialOrchestrator


def main() -> None:
    team = SequentialOrchestrator({
        "researcher": lambda prompt: "Identify the use case, users, and constraints.",
        "architect": lambda prompt: "Recommend a bounded, auditable agent architecture.",
        "reviewer": lambda prompt: "Check security, approvals, and measurable acceptance criteria.",
    })
    tasks = [
        AgentTask("researcher", "Frame an enterprise knowledge assistant."),
        AgentTask("architect", "Propose the solution architecture."),
        AgentTask("reviewer", "Review the proposed approach."),
    ]
    for output in team.run(tasks, "Build an internal policy assistant."):
        print(f"## {output.agent_name}\n{output.result}\n")


if __name__ == "__main__":
    main()
