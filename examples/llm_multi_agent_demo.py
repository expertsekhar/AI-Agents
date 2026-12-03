"""Run with: python -m examples.llm_multi_agent_demo

Requires the optional OpenAI extra and OPENAI_API_KEY. Model calls incur cost.
"""
import os

from agent_core.collaboration import (
    LLMSupervisorTeam,
    LLMTextSpecialist,
    SupervisorPlanner,
)
from agent_core.providers import OpenAIChatProvider


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY before running this model-backed demo.")

    supervisor_provider = OpenAIChatProvider()
    team = LLMSupervisorTeam(
        SupervisorPlanner(supervisor_provider, max_tasks=3),
        {
            "researcher": LLMTextSpecialist(
                "researcher", "Enterprise research analyst", OpenAIChatProvider()
            ),
            "architect": LLMTextSpecialist(
                "architect", "Enterprise solution architect", OpenAIChatProvider()
            ),
            "reviewer": LLMTextSpecialist(
                "reviewer", "Security and governance reviewer", OpenAIChatProvider()
            ),
        },
        max_context_chars=10000,
    )
    result = team.run(
        "Propose a secure internal policy knowledge assistant.",
        "Assume confidential enterprise documents and role-based access controls.",
    )
    for item in result.results:
        print(f"## {item.specialist}\n{item.output}\n")


if __name__ == "__main__":
    main()
