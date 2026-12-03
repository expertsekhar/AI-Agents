# Lab: LLM-backed Multi-Agent Collaboration

## Architecture

A supervisor model proposes a short sequence of tasks. The application validates the plan against a fixed specialist allowlist and a maximum task count. Each registered specialist then uses a ChatProvider to complete its assigned task. Outputs are appended to a bounded shared context.

This is sequential delegation, not unrestricted autonomous teamwork. Specialists do not receive tool access from this module. The application controls model calls, specialist identities, and execution order.

## Run the offline tests

    pytest tests/test_collaboration.py

## Run the model-backed example

Install the optional provider and set a key securely:

    pip install -e ".[openai]"
    export OPENAI_API_KEY="your-key"
    python -m examples.llm_multi_agent_demo

The example makes multiple model calls and may incur API charges. Configure the model through OPENAI_MODEL where supported by the provider adapter.

## Controls included

- Specialist names are checked against the application registry.
- Supervisor output must be valid JSON with an exact schema.
- Maximum delegated task count is enforced.
- Empty instructions and unknown specialists are rejected.
- Shared context is bounded by a configurable character limit.
- Specialists are instructed to treat context as untrusted reference material.

## Production hardening

- Add per-call timeouts, retries with jitter, rate limits, and an overall deadline.
- Add token-aware context budgeting and explicit source provenance.
- Apply tenant and document authorization before context enters a model prompt.
- Use structured outputs where supported and validate them locally.
- Add model and prompt versioning, evaluation datasets, cost budgets, and audit events.
- Require human approval for external side effects; this module deliberately has no action-execution tools.
- Define failure policy for partial completion and specialist disagreement.

The module is an educational collaboration pattern, not a production orchestration platform.
