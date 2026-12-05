# Technology Tradeoff Matrix

| Domain | Default / Boring Choice | When to Upgrade / Switch | Key Failure Mode to Guard |
| :--- | :--- | :--- | :--- |
| **OLTP + Relational** | PostgreSQL | Multi-region active-active -> CockroachDB/Spanner | Unbounded connections (use pooling), missing composite indexes, lock contention |
| **Time-Series / Metrics** | Postgres + TimescaleDB | Massive append-only log/event analytics -> ClickHouse | Unpartitioned tables bloating vacuum & B-tree indexes |
| **Analytical / OLAP** | DuckDB / Polars (single node) | Multi-TB concurrent BI -> ClickHouse / BigQuery | Row-by-row scans instead of columnar/vectorized execution |
| **Full-Text & Hybrid Search** | Postgres FTS + pgvector | Faceted multi-tenant search at scale -> Elasticsearch/OpenSearch | Unbounded vector recall latency without HNSW/IVF tuning |
| **Cache & Ephemeral State** | Redis / Valkey | Pure in-process hot config -> local LRU | Cache stampede, missing TTLs, using cache as sole source of truth |
| **Async Jobs & Streaming** | Postgres queue (`SKIP LOCKED`) / Redis Streams | High-throughput replayable event log -> Kafka / NATS JetStream | Poison-pill messages without dead-letter queue & idempotent consumers |
| **Backend Architecture** | Modular Monolith | Independent team/deploy scaling required -> Services/Workers | Distributed monolith (sync RPC chains + shared mutable DB) |
