# Agent architecture guide

A practical agent system separates the language model or planner from tools, memory, policy enforcement, and the execution runtime.

## Core components
- **Planner:** proposes the next action from the conversation and available tool names.
- **Runtime:** validates action shape and enforces step/time budgets.
- **Tool registry:** exposes only explicitly registered capabilities.
- **Memory:** retains a bounded conversation window.
- **Observability:** records decisions, tool calls, latency, and failures without leaking secrets.

## Design principles
1. Keep planning separate from execution.
2. Treat model output and tool output as untrusted.
3. Validate every tool argument against a schema.
4. Use allowlists, least privilege, and explicit user approval for consequential actions.
5. Bound loops and resource consumption.
6. Make state and side effects observable and auditable.
