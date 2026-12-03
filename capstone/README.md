# Capstone: Enterprise Knowledge and Action Agent

## Objective
Design an enterprise assistant that can answer questions from approved organisational knowledge and initiate narrowly scoped business workflows through governed tools.

## Reference capabilities
- Authenticated user access and role-based document filtering
- Retrieval with source references and freshness metadata
- Tool allowlisting and schema validation
- Human approval for consequential actions
- Audit trail, monitoring, and evaluation
- Clear fallback and escalation paths

## Suggested phases
1. Discovery, use-case selection, and data classification
2. Architecture and threat modelling
3. Knowledge ingestion and access-control design
4. Read-only question-answering MVP
5. Governed tool execution with approval gates
6. Evaluation, security testing, and operational readiness

## Acceptance criteria
- Answers are grounded in authorised sources.
- Users cannot retrieve documents outside their permissions.
- Unapproved actions cannot execute.
- Every tool call is traceable.
- Quality, latency, cost, and safety are measured against agreed thresholds.
