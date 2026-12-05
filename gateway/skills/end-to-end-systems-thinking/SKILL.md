---
name: end-to-end-systems-thinking
description: >-
  First-principles end-to-end systems thinking for architecture decisions, technology
  selection, distributed systems tradeoffs, bottleneck analysis, failure-mode modeling,
  and scalability design. Use when comparing stacks, debugging cross-layer issues, or
  designing resilient production systems.
---

# End-to-End Systems Thinking

Analyze systems across every layer—client, network, API, compute, storage, async queues, observability, and operations—rather than optimizing one layer in isolation.

## Core Protocol

1. **Trace the Critical Path E2E**
   - Follow a request or data record from origin to durable persistence and back.
   - Identify serialization boundaries, network hops, lock/contention points, and amplification factors (fan-out, N+1 queries, retry storms).

2. **Evaluate Tradeoffs Explicitly**
   - Consult [technology-tradeoff-matrix.md](./references/technology-tradeoff-matrix.md) when picking databases, queues, caches, or compute runtimes.
   - Consult [architecture-pattern-selector.md](./references/architecture-pattern-selector.md) to match problem shape to monolith, modular monolith, event-driven, CQRS, or microservices.

3. **Apply Structured Reasoning**
   - Use [reasoning-frameworks.md](./references/reasoning-frameworks.md) (First Principles, Pre-Mortem, Second-Order Effects, Theory of Constraints) for high-stakes decisions.

4. **Design for Failure & Operability**
   - Every external call needs timeouts, bounded retries with jitter, and idempotency where mutations occur.
   - Specify SLIs (p50/p95/p99 latency, error rate, queue lag) and how operators debug a live incident.
