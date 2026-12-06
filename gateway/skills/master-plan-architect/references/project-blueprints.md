# SSR / S+++++ Project & Enterprise Blueprints (12 Universal Archetypes)

Reference for `master-plan-architect` (paired with `$SKILLS_VAULT_DIR`, 80 GitHub repos + 22 S+ Master Skills). Pick one archetype or compose multiple modules onto a single Core Kernel.

---

## 1. N-Tier Autonomous AI Company (3 / 5 / 7 Tiers)
- **Scale**: `S1` (3-Tier Lean) → `S3` (5-Tier SME) → `S4` (7-Tier Holding).
- **Architecture**: `T0 Board HITL -> T1 C-Suite AI -> T2 System Factory (Builder/CAPA) -> T3 Dept Supervisors -> T4 Worker Pods -> T5 Independent ISO Auditor -> T6 Shared Outbox & Double-Entry Ledger`.
- **Invariants**: Maker–Checker–Auditor credential separation; HITL approval for outbound cash, PO caps, legal contracts, destructive migrations; `<= 3` auto-heal circuit breaker + staging regression gate.
- **ISO / Compliance**: `ISO 9001` (SOP/CAPA), `ISO 42001` (AI AIMS/AIIA), `ISO 27001/27701`, `ISO 31000`.
- **Pull Vault Skills**: `ai-company-closed-loop-os`, `iso-integrated-management-system`, `multi-agent-patterns`, `pydantic-ai-harness`.

## 2. 1-App Composable Multi-Department Enterprise Web OS
- **Scale**: `S2–S4` (Modular Monolith Core Kernel + Plug-and-Play Department Modules).
- **Stack**: `Next.js/React + TypeScript` (Web Shell), `Go` or `TypeScript/FastAPI` (Kernel + Domain Services), `PostgreSQL` (RLS multi-tenant + Double-Entry Ledger + Outbox), `Redis` (Cache/Session/Locks), `ClickHouse/DuckDB` (Executive BI/OLAP).
- **Invariants**: No cross-module direct SQL writes; dynamic RBAC/ABAC + Policy Approval Engine; versioned workflow rules; WORM audit log.
- **ISO / Compliance**: `ISO 25010`, `ISO 27001`, `ISO 20000`, `ISO 22301`.
- **Pull Vault Skills**: `composable-enterprise-web-os-architect`, `babok-bpmn-business-analysis`, `design-postgres-tables`, `domain-driven-design`.

## 3. Omnichannel Retail, Marketplace & Social Commerce / Livestream
- **Scale**: `S1–S4`.
- **Architecture**: Unified SKU/Variant catalog, atomic TTL stock reservation, CPQ with hard **Margin Floor**, RMA reverse-logistics state machine, KOL/KOC attribution on **Net Delivered** orders, Escrow split payouts with dispute holdbacks, `T+1` POS/QR/COD/Marketplace recon.
- **ISO / Compliance**: `ISO 9001`, `ISO 27001`, Vietnam E-Invoice `NĐ 123/TT 78`, Consumer/Return policy rules.
- **Pull Vault Skills**: `retail-omnichannel-commerce-ops`, `marketplace-platform-social-commerce`, `growth-cro-technical-seo`, `b2b-sales-meddpicc-revops`.

## 4. Fintech, Payments, Digital Wallet & AML/Risk Platform
- **Scale**: `S2–S4` (Zero-tolerance financial & security profile).
- **Stack**: `Go` or `Java/Rust` (low-latency ledger & payment router), `Python` (ML fraud/risk scoring), `PostgreSQL` (immutable append-only double-entry ledger, `BIGINT` minor units), `Redis` (sliding-window velocity & idempotency), `ClickHouse` (audit/AML analytics).
- **Invariants**: `SUM(Debit) == SUM(Credit)`; unique `idempotency_key`; timeout triggers *status inquiry*, never blind retry; 3-way recon (`Internal <-> Gateway <-> Bank`); KYC/KYB + AML + PCI-DSS v4.0 tokenization.
- **ISO / Compliance**: `ISO 20022`, `PCI-DSS v4.0`, `ISO 27001/27701`, `ISO 22301`, `ISO 31000`, local central-bank/AML rules.
- **Pull Vault Skills**: `fintech-payments-aml-risk`, `institutional-financial-modeling`, `crossborder-tax-einvoice-esg-agritech`, `soc-incident-response-secops`.

## 5. Smart Manufacturing (Industry 4.0/IoT), Supply Chain & 3PL Logistics (WMS/TMS)
- **Scale**: `S2–S4`.
- **Architecture**: Multi-level BOM/Routing, MRP netting, MES & OEE (`A×P×Q`), MQTT/OPC-UA predictive maintenance, WMS slotting/wave picking/FEFO lot trace, TMS VRP routing & e-POD/COD, S&OP + EOQ/Safety Stock (`Z × sqrt(LT×σ_D² + D²×σ_LT²)`), 3-way match (`PO <-> GRN <-> Invoice`), Incoterms 2020 landed cost.
- **ISO / Compliance**: `ISO 9001`, `ISO 45001` (OHS), `ISO 14001` (EMS/ESG), `ISO 22000` (if food/cold-chain).
- **Pull Vault Skills**: `manufacturing-iot-logistics-tms-wms`, `supply-chain-erp-lean-ops`, `timescaledb-hyperfunctions`, `iso-integrated-management-system`.

## 6. Multi-Branch F&B, Hospitality & Real Estate / PropTech / Construction
- **Scale**: `S1–S3`.
- **Architecture**: F&B Recipe BOM (`Theoretical vs Actual Food Cost %`), Central Kitchen par-level ordering, HACCP cold-chain CCPs, Hospitality `RevPAR/GOPPAR` + 2-way PMS/OTA sync; Real Estate Pro-Forma (`NOI/CapRate/DSCR/IRR`), Rent Roll + CAM true-up, Construction BOQ & Earned-Value S-Curve (`SPI/CPI` + DLP retention).
- **ISO / Compliance**: `ISO 22000 / HACCP`, `ISO 9001`, `ISO 45001`, `ISO 14001`.
- **Pull Vault Skills**: `fnb-hospitality-proptech-operations`, `institutional-financial-modeling`, `retail-omnichannel-commerce-ops`.

## 7. Healthcare / Telemedicine (FHIR), EdTech / LMS & InsurTech
- **Scale**: `S2–S4`.
- **Architecture**: `HL7 FHIR R4` resources + clinical triage/scheduling + RCM clean-claim scrubbing (non-diagnostic AI safety boundary); LMS Backward Design/Bloom + `xAPI/SCORM` cohort drop-off triggers; InsurTech underwriting rules (`Combined Ratio < 100%`) + FNOL/SIU fraud triage.
- **ISO / Compliance**: `ISO 13485/14971` (MedTech), `HIPAA`, `ISO 27701`, `VN Decree 13 PDPD` (sensitive health/child data), `ISO 42001`.
- **Pull Vault Skills**: `healthcare-edtech-insurtech-verticals`, `legal-contract-redlining-grc`, `iso-integrated-management-system`.

## 8. Enterprise Multi-Agent AI, RAG & MCP Platform
- **Scale**: `S1–S4`.
- **Architecture**: Deterministic pre-router (cache/guardrails) → Supervisor/Router (`LangGraph` / `PydanticAI`) → Typed Worker Agents + MCP sandboxed tools → Critic/Verifier; `Redis` semantic cache + `PostgreSQL/pgvector` + BM25 hybrid retrieval + reranker + `ClickHouse` traces/evals.
- **Invariants**: Tenant isolation on every retrieval/tool call, prompt-injection defense, max step/token budget, OpenTelemetry `trace_id`, automated golden-set regression evals.
- **ISO / Compliance**: `ISO/IEC 42001` (AIMS/AIIA), `ISO/IEC 27001`, `ISO 25010`.
- **Pull Vault Skills**: `multi-agent-patterns`, `context-optimization`, `mcp-builder`, `rag-engineer`, `prompt-injection-defense`, `evaluation`.

## 9. Cross-Platform App (Web + Mobile + Desktop)
- **Scale**: `S1–S3`.
- **Stack**: Shared OpenAPI/Zod/Protobuf contracts → Web (`Next.js/React/Tailwind`), Mobile (`Expo React Native` for TS velocity OR `Flutter` for custom 60/120fps rendering), Desktop (`Tauri` Rust+WebView lightweight binary).
- **Invariants**: Offline-first sync queue + optimistic UI reconciliation, WCAG AA accessibility, deep links, automated E2E + code-signing release CI.
- **Pull Vault Skills**: `ui-ux-pro-max`, `expo-native-ui`, `flutter-apply-architecture-best-practices`, `vercel-react-best-practices`, `webapp-testing`.

## 10. Ultra-Fast Data, Lakehouse & Real-Time Analytics Platform
- **Scale**: `S2–S4`.
- **Stack**: Ingestion (`Kafka/Redpanda` or CDC) → Transformation (`dbt` / `Polars` / `DuckDB` / `Iceberg` / `Parquet`) → Serving (`ClickHouse` sub-second OLAP + `PostgreSQL/TimescaleDB` + `Redis` hot aggregates + `Elasticsearch` full-text).
- **Invariants**: Partition/sort key aligned with query predicates, idempotent backfill pipelines, data quality contracts (`schema + freshness + row-count`), FinOps scan-byte guardrails.
- **Pull Vault Skills**: `clickhouse-architecture-advisor`, `chdb-sql`, `polars`, `querying-the-dbt-information-schema`, `senior-data-engineer`.

## 11. Scientific Research (NCKH) & All-Domain Deep Investigation
- **Scale**: `S1–S3`.
- **Workflow**: Question decomposition & Stop-Rules → Tier A–D evidence grading → Claim-Evidence Ledger (zero unsupported numbers) → Mixed-method statistical/EDA/SHAP analysis → Contradiction resolution → BLUF report + `BibTeX` validation + peer-review audit.
- **Pull Vault Skills**: `all-domain-deep-research-synthesis`, `PaperOrchestra`, `claim-evidence-audit`, `citation-management`, `statistical-analysis`, Official `science` plugin.

## 12. Competition / Hackathon / Pitch & Enterprise RFP / Public Tender
- **Scale**: `S1–S2` (Hackathon/Pitch) or `S3–S4` (Enterprise RFP / Đấu thầu).
- **Workflow**: Score/Rubric reverse-engineering → Go/No-Go & 100% Compliance Matrix → Differentiated Architecture + Live Working Demo (zero mock-only gaps on core claims) → Dual-Envelope Technical + BoQ Financial Case → Red-Team Defense & Oral Q&A Battlecard.
- **Pull Vault Skills**: `b2b-rfp-tender-grant-proposal-mastery`, `mbb-corporate-strategy-consulting`, `diagram-design`, `slides`, `humanizer`.
