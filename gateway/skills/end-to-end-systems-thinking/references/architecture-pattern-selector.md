# Architecture Pattern Selector

- **Modular Monolith**: Best default for 90% of apps. Enforce module boundaries in code; single deployable, ACID transactions.
- **Event-Driven / Outbox Pattern**: Use when side effects (emails, webhooks, indexing, billing) must decouple from the user request without losing reliability. Write domain state + outbox event in one DB transaction.
- **CQRS / Read Replicas / Materialized Views**: Use only when read shapes/volumes diverge sharply from write shapes.
- **Event Sourcing**: Use when full auditability, time-travel replay, or regulatory ledger semantics are mandatory; avoid for standard CRUD.
- **Workflow / Saga Orchestrator**: Use for long-running multi-step processes spanning external APIs with compensating actions on failure.
- **Agentic / Multi-Agent Pipeline**: Use single-agent + tools by default; introduce orchestrator + specialist subagents when tasks parallelize cleanly or require isolated context windows.
