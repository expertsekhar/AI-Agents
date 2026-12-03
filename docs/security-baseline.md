# Security baseline for AI agents

This is an educational baseline, not a complete production security assessment.

- **Identity:** use workload identities or a secrets manager; never hard-code credentials.
- **Least privilege:** grant each tool only the minimum permissions it needs.
- **Tool allowlisting:** do not expose arbitrary shell, SQL, filesystem, or network access.
- **Input validation:** validate tool arguments and enforce size and type limits.
- **Prompt injection:** treat retrieved documents, web pages, emails, and tool outputs as untrusted data.
- **Human approval:** require confirmation before payments, deletion, external messages, or other high-impact actions.
- **Data protection:** minimise personal data, define retention, encrypt data in transit and at rest.
- **Logging:** redact secrets and sensitive content; protect logs from unauthorised access.
- **Resilience:** set timeouts, retries with limits, rate limits, and maximum agent steps.
- **Evaluation:** test misuse, refusal behaviour, data leakage, and tool-boundary violations before release.
