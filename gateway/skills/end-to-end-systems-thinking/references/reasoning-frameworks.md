# Strategic Reasoning Frameworks for Systems Architects

Reference guide for Stage 4 & Stage 5 of `end-to-end-systems-thinking`.

---

## 1. First Principles Decomposition
Strip away "industry habit" ("everyone uses microservices + Kafka") and rebuild from **axioms**:
1. What are the irreducible physics of this problem (bytes moved, network hops, state mutations, human wait time, token latency)?
2. Which constraints are *real* (regulation, physics, budget) vs *assumed* (legacy habits)?
3. What is the simplest architecture that satisfies the real constraints with room to evolve?

## 2. Second- & Third-Order Thinking
Never stop at the 1st-order effect ("Adding a cache makes reads faster"):
- **1st order**: Reads drop from 40ms to 1ms.
- **2nd order**: Cache invalidation bugs introduce stale reads; cold-cache thundering herd can crush the DB on restart.
- **3rd order**: Engineers now maintain two schemas and distributed consistency logic — was a proper PostgreSQL composite index (`40ms -> 3ms`) strictly superior?

Ask for every major tool/tech added: *"What new failure mode, ops burden, and coupling tax does this component introduce?"*

## 3. Inversion & Pre-Mortem Checklist
Instead of asking *"How do we make this succeed?"*, ask *"How is this guaranteed to fail in production?"*:
- **Single Points of Failure**: DB primary without automated failover, single LLM provider without fallback model, single region with no degraded mode.
- **Tail-Latency Amplification**: If 1 user request fans out to 10 parallel agent/service calls each with 99% `p99=500ms`, overall `p99` degrades sharply (`1 - 0.99^10 ≈ 9.6%` probability of hitting at least one slow tail!).
- **Data Skew & Hot Partitions**: One whale tenant or viral key saturating a single shard/partition/worker.
- **Multi-Agent Pathologies**:
  - *Context Rot*: Passing bloated transcripts degrades decision accuracy and inflates cost.
  - *Ping-Pong Loops*: Supervisor and worker re-delegating endlessly without a step cap or state-delta check.
  - *Silent Tool Hallucination*: Agent fabricates success without deterministic post-check verification.
- **Cost Runaway**: Unbounded retry storms on paid APIs/LLMs, unindexed analytical scans (`SELECT *` on columnar stores), unthrottled agent fan-out.

## 4. Cynefin Decision Routing (Match Process to Problem Type)
- **Clear (Known-Knowns)**: Use standard checklists, proven libraries, deterministic code (do NOT use an LLM where a 10-line SQL query or regex suffices).
- **Complicated (Known-Unknowns)**: Expert analysis, benchmarks, ADR comparison, prototypes before committing.
- **Complex (Unknown-Unknowns — e.g., open-ended AI agents, new product UX)**: Small safe-to-fail probes, eval harnesses, feature flags, rapid feedback loops before heavy infra investment.
- **Chaotic (Active outage / security incident)**: Stabilize and contain blast radius first (circuit-break, rollback, isolate), diagnose root cause second.

## 5. Buy vs. Build vs. Compose Rule
- **Buy / Managed SaaS**: Commodity undifferentiated heavy lifting (Auth/IdP, payments, email, basic observability) unless data sovereignty forbids it.
- **Compose Open-Source**: Core infrastructure with high leverage (Postgres, ClickHouse, DuckDB, Redis, OpenTelemetry, LangGraph/temporal).
- **Build Custom**: Only your true business differentiator, domain-specific decision engine, and proprietary data/eval moat.

## 6. Lightweight Architecture Decision Record (ADR) Template
When concluding a major design decision, summarize crisply:
- **Context & Constraints**: Key SLOs, scale, team, compliance.
- **Decision**: Chosen stack/topology in 2–3 sentences.
- **Alternatives Considered & Why Rejected**: Concrete trade-offs, not strawmen.
- **Consequences & Risks**: Known downsides + mitigations.
- **Revisit Trigger**: Exact measurable threshold (e.g., *"Split analytics out of Postgres to ClickHouse when table > 200M rows or analytical p95 > 400ms"*).
