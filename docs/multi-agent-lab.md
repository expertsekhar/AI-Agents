# Lab: Multi-agent orchestration

## Goal
Understand how specialist agents can collaborate through a controlled workflow.

## Run
```bash
python -m examples.multi_agent_demo
pytest tests/test_orchestration.py
```

## Experiment
- Add a compliance specialist.
- Change the execution order.
- Deliberately reference an unknown specialist and observe the safe failure.
- Define an output contract for each specialist.

The included orchestrator uses ordinary Python functions to make control flow explicit. It does not create autonomous model agents by itself.
