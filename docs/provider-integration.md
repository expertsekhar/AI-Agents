# Model-provider integration

The core agent loop is provider-neutral. A planner implements the `next_action` contract, while a provider adapter handles model API calls.

## Optional OpenAI adapter

Install the optional dependency:

```bash
pip install -e ".[openai]"
```

Set credentials in your local environment (do not commit them):

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4.1-mini"
```

Then construct `OpenAIChatProvider` and `JSONActionPlanner`. See `agent_core/providers.py`.

## Production considerations

- Prefer provider-native structured outputs over unconstrained JSON text.
- Validate every action again in the runtime.
- Add timeouts, retry budgets, rate limits, and spend limits.
- Redact sensitive data before sending prompts to a provider.
- Record model, prompt version, latency, token usage, and outcome.
- Keep provider credentials in a secrets manager or workload identity.
