#!/usr/bin/env python3
"""Scan all cloned repos, build SQLite FTS5 catalog, materialize Tier S+ curated packs, and sync plugin skills."""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("SKILLS_VAULT_DIR", Path.home() / "skills-vault"))
REPOS_DIR = VAULT_ROOT / "repos"
INDEX_DIR = VAULT_ROOT / "index"
DB_PATH = INDEX_DIR / "skills_catalog.db"
CATALOG_JSON_PATH = INDEX_DIR / "catalog.json"
CATALOG_MD_PATH = INDEX_DIR / "CATALOG.md"
CURATED_PACKS_DIR = VAULT_ROOT / "curated-packs"
GATEWAY_DIR = VAULT_ROOT / "gateway"
PLUGIN_DIR = Path(
    os.environ.get(
        "ANTIGRAVITY_PLUGIN_DIR",
        Path.home() / ".gemini" / "config" / "plugins" / "skills-vault-gateway",
    )
)

CURATED_PACKS: dict[str, list[str]] = {
    "gh-multiagent-systems": [
        "latent-briefing", "multi-agent-patterns", "instruction-surface-security",
        "pydantic-ai-harness", "filesystem-context", "evaluation",
        "long-horizon-prompting", "design-task", "project-development",
        "building-pydantic-ai-agents", "build-flow", "tool-design",
        "memory-systems", "connect-tools-and-mcp", "design-agent",
        "context-fundamentals", "context-compression", "context-optimization",
        "google-cloud-solution-agentic-ai-bidirectional-streaming", "mcp-builder",
        "rag-engineer", "ai-pipeline-orchestration", "langgraph",
        "llm-app-patterns", "ai-engineering-toolkit", "rag-implementation",
        "ai-engineer", "recursive-context-pruning-token-budgeting",
        "ai-inference-service-mesh",
        "google-cloud-solution-rag-enterprise-search-gke-sqldb",
        "prompt-injection-defense", "llm-application-dev-ai-assistant",
        "llm-application-dev-langchain-agent", "llm-cost-optimizer",
        "test-crewai-project", "call-deployed-crew", "pydantic", "add-redis-iris",
    ],
    "gh-fast-data-analytics": [
        "chdb-sql", "postgres", "pgvector-semantic-search", "chdb-datastore",
        "find-hypertable-candidates", "elasticsearch-query-optimization",
        "querying-the-dbt-information-schema", "clickhouse-managed-postgres-rca",
        "supabase-postgres-best-practices", "postgres-hybrid-text-search",
        "neon-realtime", "timescaledb-hyperfunctions",
        "mongodb-atlas-stream-processing", "redis-semantic-cache",
        "elasticsearch-index-design", "elasticsearch-search-relevance",
        "redis-search", "mongodb-query-optimizer",
        "answering-natural-language-questions-with-dbt", "design-postgres-tables",
        "elasticsearch-esql", "clickhouse-architecture-advisor", "redis-core",
        "mongodb-schema-design", "neon-functions", "polars",
        "vector-database-engineer", "senior-data-engineer",
        "spanner-graph-query-tuning", "schema-exploration",
        "migrate-postgres-tables-to-hypertables",
        "mongodb-natural-language-querying", "mongodb", "kibana-context-engine",
        "supabase", "kibana-workflows",
    ],
    "gh-enterprise-architecture": [
        "refactor-module", "terraform-stacks", "terraform-style-guide",
        "security-audit", "terraform-policy", "sharp-edges", "cloudflare",
        "workers-profiling", "audit-context-building", "semgrep",
        "google-cloud-solution-n-tier-serverless-web-app",
        "microservices-patterns", "kubernetes-architect", "grpc-golang",
        "workflow-orchestration-patterns", "k8s-security-policies",
        "google-cloud-solution-event-driven-decoupling",
        "architecture-patterns", "event-sourcing-architect",
        "domain-driven-design", "api-design-principles",
        "c4-architecture-c4-architecture", "cqrs-implementation",
        "deployment-pipeline-design", "saga-orchestration", "graphql-architect",
        "aws-solution-architect", "docker-patterns",
        "distributed-debugging-debug-trace", "interview-system-designer",
        "mantis-architecture", "c4-component", "projection-patterns",
        "terraform-search-import", "terraform-test", "ossfuzz",
    ],
    "gh-elite-coding": [
        "requesting-code-review", "receiving-code-review", "tdd",
        "code-simplification", "karpathy-guidelines", "test-driven-development",
        "code-review", "systematic-debugging", "executing-plans",
        "vercel-react-best-practices", "constraint-driven-development",
        "subagent-driven-development", "gstack", "ponytail",
        "vercel-composition-patterns", "performance-optimization",
        "writing-plans", "debugging-and-error-recovery",
        "incremental-implementation", "setup-ts-deep-modules", "handoff",
        "doubt-driven-development", "gstack-review", "brainstorming",
        "verification-before-completion", "caveman-commit", "gstack-ship",
        "plan-ceo-review", "setup-pre-commit", "caveman-compress", "caveman",
        "ctx-stats", "api-and-interface-design", "spec-driven-development",
        "webapp-testing", "improve-codebase-architecture", "graphify",
        "ctx-doctor", "pdf", "xlsx", "skill-creator",
        "python-performance-optimization", "pptx", "docx", "writing-skills",
        "safe-refactor", "devex-review", "plan-devex-review",
    ],
    "gh-deep-research": [
        "paper-autoraters", "outline-agent", "paper-orchestra",
        "literature-review-agent", "claim-evidence-audit", "plotting-agent",
        "section-writing-agent", "last30days", "literature-review",
        "citation-management", "matplotlib", "peer-review",
        "statistical-analysis", "market-research-reports", "verify-citations",
        "gemini-deep-research", "hypogenic", "scholar-evaluation",
        "deep-research-framework", "scientific-visualization",
        "exploratory-data-analysis", "scientific-writing", "meta-research",
        "senior-ml-engineer", "paper-writing-bench",
        "scientific-thinking-literature-review", "bgpt-paper-search",
        "scientific-thinking-scholar-evaluation", "papers-skill",
        "parallel-web", "paper-lookup", "scientific-db-openalex-database",
        "litreview", "research-ops", "research-summarizer",
        "invokely-statistics",
        "agent-reach", "understand", "understand-domain",
        "huggingface-papers", "scientific-problem-selection",
    ],
    "gh-product-ui-writing": [
        "slides", "design", "ui-ux-pro-max", "design-system", "humanizer",
        "impeccable", "expo-native-ui", "flutter-build-responsive-layout",
        "expo-animation", "design-taste-frontend", "diagram-design",
        "animate-expo", "flutter-apply-architecture-best-practices",
        "pick-ui-library", "expo-web-to-native",
        "flutter-setup-declarative-routing", "expo-router",
        "flutter-add-widget-test", "expo-design-system", "apple-design",
        "expo-project-structure", "emil-design-eng", "learn-taste",
        "spec-to-repo", "orch-build-mvp", "writing-guidelines",
        "saas-scaffolder", "markdown-mermaid-writing", "content-humanizer",
        "idea-os", "ui-styling", "flutter-add-widget-preview",
        "dart-write-documentation", "banner-design", "animate",
        "frontend-slides-frontend-slides", "frontend-slides",
        "react-native-design", "ios-screens", "vercel-react-native-skills",
    ],
    "gh-google-antigravity": [
        "gh-retrieving-developer-knowledge", "gh-firebase-ai-logic-basics",
        "google-agents-cli-onboarding", "google-agents-cli-workflow",
        "setup-agystack", "gemini-api", "google-agents-cli-observability",
        "google-agents-cli-scaffold", "gemini-live-api", "egm-bootstrap",
        "egm-brainstorm", "egm-draft", "egm-lite", "egm-resolve",
        "firebase-analytics", "always-verify-gcp", "gh-firebase-firestore",
        "google-agents-cli-eval", "enhance-prompt", "cloud-run-basics",
        "developing-genkit-go", "gh-firebase-basics", "gh-gcloud",
        "site-md", "stitch-upload-to-stitch", "mantis-calibrate",
        "taste-design", "gke-observability", "gh-bigquery-observability",
        "mantis-advise", "migrate-to-rust", "unsafe-rust",
        "cloud-monitoring-metric-selection", "google-agents-cli-publish",
        "agent-platform-rag-engine-management", "cloud-operator-admin-setup",
    ],
    "gh-business-finance-legal": [
        "equity-research-report", "deep-fundamental-underwriting",
        "portfolio-risk-report", "portfolio-stress-test",
        "portfolio-construction-optimizer", "thesis-integrity-audit",
        "variant-perception-detection", "capital-preservation-protocol",
        "crisis-capital-allocation", "options-strategy-advisor",
        "backtest-expert", "technical-analyst", "investment-quick-screen",
        "analyzing-competitive-moat-durability", "analyzing-competitive-landscapes",
        "analyzing-capital-structure-optimization", "analyzing-burn-multiple-efficiency",
        "analyzing-customer-cohort-economics", "analyzing-cross-border-deal-structures",
        "analyzing-cross-border-tax-structuring", "analyzing-anti-trust-risk",
        "analyzing-corporate-governance-effectiveness", "analyzing-credit-agreement-terms",
        "analyzing-debt-capacity-and-structure", "analyzing-add-on-acquisition-candidates",
        "stripe-best-practices", "stripe-implementation-planner",
        "stripe-apps", "stripe-pay", "metronome",
    ],
    "gh-growth-marketing-product": [
        "ai-seo", "programmatic-seo", "cro", "copywriting", "copy-editing",
        "content-strategy", "competitor-profiling", "customer-research",
        "marketing-plan", "marketing-psychology", "marketing-loops",
        "marketing-council", "product-marketing", "pricing", "offers", "launch",
        "onboarding", "churn-prevention", "ab-testing", "attribution",
        "conversion-tracking", "cold-email", "create-prd", "outcome-roadmap",
        "prioritization-frameworks", "pre-mortem", "strategy-red-team",
        "stakeholder-map", "cohort-analysis", "ab-test-analysis",
        "job-stories", "intended-vs-implemented",
    ],
    "gh-executive-council-healthcare-ops": [
        "boardroom", "ceo-advisor", "cfo-advisor", "chief-ai-officer-advisor",
        "chief-customer-officer-advisor", "caio-review", "cfo-review", "cco-review",
        "cdo-review", "board-deck-builder", "change-management", "capacity-planner",
        "business-investment-advisor", "business-operations-skills",
        "specialized-master-plan-architect",
        "auditing-hipaa-compliance", "designing-clinical-decision-support",
        "designing-clinical-trials", "analyzing-clinical-trial-data",
        "analyzing-pharmacovigilance-data", "conducting-health-economics-research",
        "assessing-drug-interactions", "510k-premarket-notification",
        "clinical-trial-agreement", "coding-telehealth-services",
        "analyzing-health-insurance-plans", "analyzing-banking-system-health",
        "adverse-event-reporting-policy", "conducting-health-impact-assessments",
        "analyzing-clinical-data-warehouses",
    ],
    "gh-ai-ml-data-modalities": [
        # Time-Series, Forecasting, Signals & Anomaly (6)
        "timesfm-forecasting", "aeon", "statsmodels", "neurokit2",
        "neuropixels-analysis", "elasticsearch-anomaly-detection",
        # Tabular, Classical ML, Bayesian, Survival, Big-Data & Explainability (9)
        "scikit-learn", "shap", "pymc", "scikit-survival", "umap-learn",
        "dask", "vaex", "zarr-python", "uncertainty-and-units",
        # Deep Learning, RL, Computer Vision, Video & Medical Imaging (8)
        "pytorch-lightning", "huggingface-vision-trainer", "stable-baselines3",
        "pydicom", "histolab", "pathml", "imaging-data-commons",
        "engineering-video-streaming-engineer",
        # NLP, LLM Post-Training, Embeddings & Datasets (7)
        "transformers", "trl-training", "train-sentence-transformers",
        "huggingface-datasets", "huggingface-lora-space-builder",
        "embedding-anisotropy-check", "engineering-llm-post-training-engineer",
        # Audio/Voice, Graph/GNN & Geospatial/GeoAI (6)
        "engineering-voice-ai-integration-engineer", "torch-geometric", "networkx",
        "engineering-knowledge-graph-engineer", "geopandas", "gis-geoai-ml-engineer",
        # AI/Data Engineering, Remediation & Bio/Molecular (4)
        "engineering-ai-engineer", "engineering-data-engineer",
        "engineering-ai-data-remediation-engineer", "rdkit",
    ],
}

PACK_DESCRIPTIONS: dict[str, str] = {
    "gh-multiagent-systems": (
        "Multi-agent systems, orchestration, LangGraph, PydanticAI, CrewAI, MCP builder, "
        "RAG engineering, context compression/pruning, memory systems, long-horizon prompting, "
        "prompt injection defense, and LLM cost/eval optimization."
    ),
    "gh-fast-data-analytics": (
        "High-performance databases and analytics: PostgreSQL, pgvector semantic search, "
        "TimescaleDB hypertables, ClickHouse/chDB, Elasticsearch/Kibana ES|QL, MongoDB, "
        "Redis semantic cache, dbt, Polars, Supabase, Neon, and Spanner Graph."
    ),
    "gh-enterprise-architecture": (
        "Enterprise architecture, cloud, DevSecOps, and distributed systems: DDD, CQRS, "
        "Event Sourcing, Saga, C4 architecture, Kubernetes/k8s security, Terraform stacks/policy, "
        "Cloudflare Workers, gRPC, GraphQL, Semgrep, OSSFuzz, and security audits."
    ),
    "gh-elite-coding": (
        "Elite software engineering, agentic coding workflows, and QA: TDD, systematic debugging, "
        "Karpathy guidelines, gstack, ponytail, graphify, caveman token compression, "
        "Vercel React/TS best practices, Python performance, code review, and pdf/docx/xlsx/pptx."
    ),
    "gh-deep-research": (
        "Deep scientific research and academic paper workflows: PaperOrchestra, literature review, "
        "citation verification, claim-evidence audit, matplotlib scientific visualization, "
        "statistical analysis, peer review, OpenAlex, and Gemini deep research."
    ),
    "gh-product-ui-writing": (
        "UI/UX taste, frontend engineering, mobile apps, diagrams, and technical writing: "
        "ui-ux-pro-max, impeccable, taste-skill, emil-design-eng, Expo/React Native, Flutter, "
        "diagram-design, Mermaid, frontend-slides, and humanizer."
    ),
    "gh-google-antigravity": (
        "Official Google, Gemini, Firebase, GCP, and Antigravity ecosystem skills: Gemini API, "
        "Gemini Live API, Google Agents CLI, Firebase/Firestore, Cloud Run, GKE/BigQuery "
        "observability, always-verify-gcp, agystack, mantis, and Rust migration/safety."
    ),
    "gh-business-finance-legal": (
        "Tier S+ institutional finance, equity research, M&A/capital markets, legal/antitrust/tax, "
        "unit economics, and fintech/Stripe billing architecture across global industries."
    ),
    "gh-growth-marketing-product": (
        "Tier S+ growth engineering, AI SEO & programmatic SEO, CRO, copywriting, pricing strategy, "
        "PM PRDs, outcome roadmaps, pre-mortem red-teaming, and cohort/A-B analytics."
    ),
    "gh-executive-council-healthcare-ops": (
        "Tier S+ C-suite executive boardroom advisors & adversarial reviewers (CEO, CFO, CAIO, CCO, CDO, "
        "investment, capacity planning, change management) plus healthcare, clinical trials, pharmacovigilance, "
        "HIPAA/FDA 510(k) regulatory, and enterprise operations across domains."
    ),
    "gh-ai-ml-data-modalities": (
        "10-modality AI/ML & Data Specialist pack: Computer Vision, Video, Medical Imaging (pydicom, histolab, pathml), "
        "NLP/LLM Post-Training (transformers, trl-training, anisotropy), Speech/Voice AI, Time-Series/Forecasting "
        "(timesfm-forecasting, aeon, statsmodels), Tabular/Bayesian/SHAP (scikit-learn, shap, pymc, scikit-survival), "
        "Graph/GNN (torch-geometric, networkx), GeoAI (geopandas, gis-geoai-ml-engineer), RL (stable-baselines3), and Big Data (dask, vaex, zarr-python)."
    ),
}

CURATED_TARGET = sum(len(v) for v in CURATED_PACKS.values())

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
    ".next", "vendor", "tests", "fixtures", "expected", "benchmarks", "scorecards",
}
DOC_IGNORE_NAMES = {
    "readme.md", "changelog.md", "license.md", "contributing.md",
    "code_of_conduct.md", "security.md", "claude.md", "agents.md",
    "gemini.md", "architecture.md", "catalog.md", "benchmarks.md",
    "design.md", "support.md", "releasing.md", "vendor.md",
    "sponsoring.md", "validation.md", "notice.md",
}
SPEC_PARENT_DIRS = {"agents", "commands", "prompts", "skills", "rules"}
AGGREGATOR_REPOS = {
    "sickn33/agentic-awesome-skills",
    "VoltAgent/awesome-agent-skills",
    "ComposioHQ/awesome-claude-skills",
    "LeoYeAI/agent-master-skills",
    "seb1n/awesome-ai-agent-skills",
    "dipakkr/awesome-agent-skills",
    "libukai/awesome-agent-skills",
}
CURATED_PREFIXES = (
    "gh-",
    "llm-application-dev-",
    "scientific-thinking-",
    "scientific-db-",
    "distributed-debugging-",
    "google-cloud-solution-",
)


def slugify(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def parse_frontmatter_and_preview(text: str) -> tuple[dict[str, str], str]:
    """Parse lightweight YAML frontmatter + return body preview."""
    meta: dict[str, str] = {}
    body = text
    if text.startswith("---"):
        lines = text.splitlines()
        end_idx = None
        for i in range(1, min(len(lines), 120)):
            if lines[i].strip() in ("---", "..."):
                end_idx = i
                break
        if end_idx is not None:
            fm_lines = lines[1:end_idx]
            body = "\n".join(lines[end_idx + 1 :])
            i = 0
            while i < len(fm_lines):
                line = fm_lines[i]
                m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
                if m:
                    key = m.group(1).strip().lower()
                    val = m.group(2).strip()
                    if val in (">", ">-", "|", "|-"):
                        block: list[str] = []
                        i += 1
                        while i < len(fm_lines) and (fm_lines[i].startswith((" ", "\t")) or fm_lines[i].strip() == ""):
                            block.append(fm_lines[i].strip())
                            i += 1
                        meta[key] = " ".join(x for x in block if x).strip()
                        continue
                    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                        val = val[1:-1]
                    meta[key] = val
                i += 1

    # Extract fallback description & preview
    clean_lines: list[str] = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("```") or s.startswith("---"):
            continue
        clean_lines.append(s)
        if sum(len(x) for x in clean_lines) >= 1200:
            break
    preview = re.sub(r"\s+", " ", " ".join(clean_lines))[:1200]
    return meta, preview


def extract_fallback_desc(body_preview: str) -> str:
    return body_preview[:360].strip()


def discover_items() -> list[dict]:
    items: list[dict] = []
    scan_roots: list[tuple[str, Path]] = []
    sovereign_dir = VAULT_ROOT / "sovereign-memory"
    if sovereign_dir.is_dir():
        scan_roots.append(("sovereign-cleanroom", sovereign_dir))
    if REPOS_DIR.is_dir():
        for repo_dir in sorted(REPOS_DIR.iterdir()):
            if repo_dir.is_dir():
                scan_roots.append((repo_dir.name.replace("__", "/", 1), repo_dir))
    if not scan_roots:
        return items

    for repo_name, repo_dir in scan_roots:

        for root, dirs, files in os.walk(repo_dir):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith(".git"))
            root_path = Path(root)
            rel_dir = root_path.relative_to(repo_dir)
            rel_parts = [p.lower() for p in rel_dir.parts]

            # Check SKILL.md first
            skill_md = None
            for fname in files:
                if fname.lower() == "skill.md":
                    skill_md = root_path / fname
                    break

            if skill_md is not None:
                try:
                    raw = skill_md.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                meta, preview = parse_frontmatter_and_preview(raw)
                parent_slug = slugify(root_path.name if root_path != repo_dir else repo_dir.name.split("__", 1)[-1])
                fm_slug = slugify(meta.get("name", ""))
                slug = fm_slug or parent_slug
                name = meta.get("name") or root_path.name
                desc = meta.get("description") or extract_fallback_desc(preview)
                items.append(
                    _make_item(
                        repo_name=repo_name,
                        repo_dir=repo_dir,
                        file_path=skill_md,
                        kind="skill",
                        slug=slug,
                        name=name,
                        desc=desc,
                        preview=preview,
                        meta=meta,
                        parent_slug=parent_slug,
                        rel_parts=rel_parts,
                    )
                )
                continue

            # Otherwise check standalone agent/command/spec .md files
            in_spec_dir = any(p in SPEC_PARENT_DIRS for p in rel_parts)
            is_agency_agents = repo_name == "msitarzewski/agency-agents" and len(rel_parts) >= 1
            if not (in_spec_dir or is_agency_agents):
                continue

            for fname in sorted(files):
                if not fname.lower().endswith(".md"):
                    continue
                if fname.lower() in DOC_IGNORE_NAMES:
                    continue
                # Skip reference docs inside references/ or docs/
                if any(p in ("references", "reference", "docs", "examples", "sections", "shared") for p in rel_parts):
                    continue
                fpath = root_path / fname
                try:
                    raw = fpath.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                if not raw.startswith("---") and not is_agency_agents:
                    continue
                meta, preview = parse_frontmatter_and_preview(raw)
                if not (meta.get("name") or meta.get("description") or is_agency_agents):
                    continue
                stem_slug = slugify(fpath.stem)
                fm_slug = slugify(meta.get("name", ""))
                slug = stem_slug or fm_slug
                name = meta.get("name") or fpath.stem
                desc = meta.get("description") or extract_fallback_desc(preview)
                kind = "agent" if ("agents" in rel_parts or is_agency_agents) else "spec"
                items.append(
                    _make_item(
                        repo_name=repo_name,
                        repo_dir=repo_dir,
                        file_path=fpath,
                        kind=kind,
                        slug=slug,
                        name=name,
                        desc=desc,
                        preview=preview,
                        meta=meta,
                        parent_slug=stem_slug,
                        rel_parts=rel_parts,
                    )
                )
    return items


def _make_item(
    *,
    repo_name: str,
    repo_dir: Path,
    file_path: Path,
    kind: str,
    slug: str,
    name: str,
    desc: str,
    preview: str,
    meta: dict[str, str],
    parent_slug: str,
    rel_parts: list[str],
) -> dict:
    keys: set[str] = set()
    if slug:
        keys.add(slug)
    if parent_slug:
        keys.add(parent_slug)
    fm_slug = slugify(meta.get("name", ""))
    if fm_slug:
        keys.add(fm_slug)

    # Check plugin-prefixed keys (e.g., plugins/<plugin>/skills/<skill>)
    if "plugins" in rel_parts:
        p_idx = rel_parts.index("plugins")
        if p_idx + 1 < len(rel_parts):
            plug_slug = slugify(rel_parts[p_idx + 1])
            if plug_slug and parent_slug:
                keys.add(f"{plug_slug}-{parent_slug}")
            if plug_slug and slug:
                keys.add(f"{plug_slug}-{slug}")

    if len(rel_parts) >= 2:
        keys.add(f"{slugify(rel_parts[-2])}-{parent_slug}")

    # Repo-level fallback key (e.g., DietrichGebert/ponytail, Graphify-Labs/graphify)
    repo_short = slugify(repo_name.split("/", 1)[-1])
    if len(rel_parts) <= 2 and parent_slug in (repo_short, "skill"):
        keys.add(repo_short)

    kw_parts = [
        slug.replace("-", " "),
        parent_slug.replace("-", " "),
        repo_name.replace("/", " ").replace("-", " "),
        meta.get("tags", ""),
        " ".join(rel_parts),
    ]
    keywords = re.sub(r"\s+", " ", " ".join(kw_parts)).strip()

    return {
        "slug": slug,
        "name": name,
        "repo": repo_name,
        "kind": kind,
        "pack": "",
        "is_curated": 0,
        "description": re.sub(r"\s+", " ", desc).strip()[:500],
        "keywords": keywords[:500],
        "rel_path": str(file_path.relative_to(repo_dir)),
        "abs_path": str(file_path),
        "body_preview": preview,
        "lookup_keys": keys,
        "is_aggregator": repo_name in AGGREGATOR_REPOS or "plugins/agentic-awesome-skills" in str(file_path),
    }


def _candidate_rank(item: dict, desired_slug: str) -> tuple:
    # Lower tuple is better
    exact_slug = 0 if (item["slug"] == desired_slug or desired_slug in item["lookup_keys"]) else 1
    is_sovereign = 0 if item["repo"] == "sovereign-cleanroom" else 1
    not_agg = 0 if not item["is_aggregator"] else 1
    is_skill = 0 if item["kind"] == "skill" else 1
    not_openclaw = 0 if ".openclaw" not in item["rel_path"] else 1
    path_depth = len(Path(item["rel_path"]).parts)
    return (exact_slug, is_sovereign, not_agg, is_skill, not_openclaw, path_depth, item["repo"], item["rel_path"])


def match_curated_skills(items: list[dict]) -> tuple[dict[str, list[dict]], list[dict]]:
    by_key: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        for k in item["lookup_keys"]:
            if k:
                by_key[k].append(item)

    matched_by_pack: dict[str, list[dict]] = {}
    unmatched: list[dict] = []

    for pack_name, skill_names in CURATED_PACKS.items():
        pack_entries: list[dict] = []
        for sname in skill_names:
            desired = slugify(sname)
            candidates = list(by_key.get(desired, []))

            if not candidates:
                # Try normalized aliases
                alt_keys: list[str] = []
                for pref in CURATED_PREFIXES:
                    if desired.startswith(pref):
                        alt_keys.append(desired[len(pref) :])
                # Handle doubled names like c4-architecture-c4-architecture or frontend-slides-frontend-slides
                half = len(desired) // 2
                if len(desired) % 2 == 1 and desired[half] == "-" and desired[:half] == desired[half + 1 :]:
                    alt_keys.append(desired[:half])
                for ak in alt_keys:
                    candidates.extend(by_key.get(ak, []))

            if candidates:
                candidates.sort(key=lambda it: _candidate_rank(it, desired))
                best = candidates[0]
                best["is_curated"] = 1
                if not best["pack"]:
                    best["pack"] = pack_name
                pack_entries.append(
                    {
                        "curated_name": sname,
                        "matched_slug": best["slug"],
                        "repo": best["repo"],
                        "kind": best["kind"],
                        "description": best["description"],
                        "abs_path": best["abs_path"],
                        "rel_path": best["rel_path"],
                    }
                )
            else:
                unmatched.append({"pack": pack_name, "curated_name": sname})
        matched_by_pack[pack_name] = pack_entries

    return matched_by_pack, unmatched


def materialize_curated_packs(matched_by_pack: dict[str, list[dict]]) -> None:
    if CURATED_PACKS_DIR.exists():
        shutil.rmtree(CURATED_PACKS_DIR)
    CURATED_PACKS_DIR.mkdir(parents=True, exist_ok=True)

    for pack_name, entries in matched_by_pack.items():
        pdir = CURATED_PACKS_DIR / pack_name
        pdir.mkdir(parents=True, exist_ok=True)
        for entry in entries:
            src = Path(entry["abs_path"])
            target_dir = pdir / entry["curated_name"]
            if src.name.lower() == "skill.md":
                try:
                    target_dir.symlink_to(src.parent, target_is_directory=True)
                except FileExistsError:
                    pass
            else:
                target_dir.mkdir(parents=True, exist_ok=True)
                (target_dir / "SKILL.md").symlink_to(src)


def build_sqlite_db(items: list[dict]) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    tmp_db = INDEX_DIR / "skills_catalog.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(
            """
            PRAGMA journal_mode=WAL;
            CREATE TABLE skills (
                id INTEGER PRIMARY KEY,
                slug TEXT NOT NULL,
                name TEXT NOT NULL,
                repo TEXT NOT NULL,
                kind TEXT NOT NULL,
                pack TEXT NOT NULL,
                is_curated INTEGER NOT NULL DEFAULT 0,
                description TEXT NOT NULL,
                keywords TEXT NOT NULL,
                rel_path TEXT NOT NULL,
                abs_path TEXT NOT NULL UNIQUE,
                body_preview TEXT NOT NULL
            );
            CREATE INDEX idx_skills_slug ON skills(slug);
            CREATE INDEX idx_skills_pack ON skills(pack);
            CREATE INDEX idx_skills_curated ON skills(is_curated);
            CREATE VIRTUAL TABLE skills_fts USING fts5(
                slug, name, pack, description, keywords, body_preview,
                content='skills', content_rowid='id',
                tokenize='porter unicode61'
            );
            """
        )

        rows = [
            (
                it["slug"],
                it["name"],
                it["repo"],
                it["kind"],
                it["pack"],
                it["is_curated"],
                it["description"],
                it["keywords"],
                it["rel_path"],
                it["abs_path"],
                it["body_preview"],
            )
            for it in items
        ]
        conn.executemany(
            """
            INSERT OR IGNORE INTO skills (
                slug, name, repo, kind, pack, is_curated,
                description, keywords, rel_path, abs_path, body_preview
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.execute("INSERT INTO skills_fts(skills_fts) VALUES('rebuild')")
        conn.commit()
    finally:
        conn.close()

    tmp_db.replace(DB_PATH)


def write_catalog_files(
    items: list[dict],
    matched_by_pack: dict[str, list[dict]],
    unmatched: list[dict],
) -> None:
    repo_counts: dict[str, int] = defaultdict(int)
    for it in items:
        repo_counts[it["repo"]] += 1

    total_matched = sum(len(v) for v in matched_by_pack.values())
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_indexed": len(items),
        "total_repos_with_items": len(repo_counts),
        "curated_target": CURATED_TARGET,
        "curated_matched": total_matched,
        "unmatched_curated": unmatched,
        "packs": matched_by_pack,
        "repo_counts": dict(sorted(repo_counts.items())),
    }
    CATALOG_JSON_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md_lines = [
        "# Skills Vault Catalog",
        "",
        f"- **Generated**: {payload['generated_at']}",
        f"- **Total Indexed Skills/Specs**: {len(items)} across {len(repo_counts)} repositories",
        f"- **Curated Skills Matched**: {total_matched}/{CURATED_TARGET}",
        "",
        "## Curated Packs Summary",
        "",
        "| Pack | Matched / Target | Description |",
        "| :--- | :---: | :--- |",
    ]
    for pname, target_list in CURATED_PACKS.items():
        matched_list = matched_by_pack.get(pname, [])
        md_lines.append(f"| `{pname}` | {len(matched_list)}/{len(target_list)} | {PACK_DESCRIPTIONS[pname]} |")

    for pname, matched_list in matched_by_pack.items():
        md_lines.extend(["", f"## `{pname}` ({len(matched_list)} skills)", "", "| Skill | Source Repo | Path |", "| :--- | :--- | :--- |"])
        for entry in matched_list:
            md_lines.append(f"| `{entry['curated_name']}` | `{entry['repo']}` | `{entry['abs_path']}` |")

    if unmatched:
        md_lines.extend(["", f"## Unmatched Curated Names ({len(unmatched)})", ""])
        for u in unmatched:
            md_lines.append(f"- `{u['pack']}` / `{u['curated_name']}`")

    CATALOG_MD_PATH.write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def sync_antigravity_plugin(matched_by_pack: dict[str, list[dict]]) -> None:
    """Sync 5 core gateway skills, AGENTS.md, and 7 curated pack router skills into the global plugin."""
    plugin_rules = PLUGIN_DIR / "rules"
    plugin_skills = PLUGIN_DIR / "skills"
    plugin_rules.mkdir(parents=True, exist_ok=True)
    plugin_skills.mkdir(parents=True, exist_ok=True)

    # 1. Copy AGENTS.md as a real file
    src_agents = GATEWAY_DIR / "rules" / "AGENTS.md"
    if src_agents.exists():
        shutil.copy2(src_agents, plugin_rules / "AGENTS.md")

    # 2. Copy the 5 core Always-On skills as real directories
    src_core_skills = GATEWAY_DIR / "skills"
    if src_core_skills.is_dir():
        for sdir in src_core_skills.iterdir():
            if sdir.is_dir():
                dst = plugin_skills / sdir.name
                if dst.exists() or dst.is_symlink():
                    shutil.rmtree(dst, ignore_errors=True)
                    if dst.is_symlink():
                        dst.unlink()
                shutil.copytree(sdir, dst)

    # 2b. Promote top-level UI/UX Pro Max directly into gateway plugin skills
    uiux_src = REPOS_DIR / "nextlevelbuilder__ui-ux-pro-max-skill" / ".claude" / "skills" / "ui-ux-pro-max"
    if uiux_src.is_dir():
        uiux_dst = plugin_skills / "ui-ux-pro-max"
        if uiux_dst.exists() or uiux_dst.is_symlink():
            shutil.rmtree(uiux_dst, ignore_errors=True)
            if uiux_dst.is_symlink():
                uiux_dst.unlink()
        shutil.copytree(uiux_src, uiux_dst)

    # 3. Generate the Curated Pack Router skills
    for pname, entries in matched_by_pack.items():
        pdir = plugin_skills / pname
        pdir.mkdir(parents=True, exist_ok=True)
        skill_names_preview = ", ".join(e["curated_name"] for e in entries[:12])
        desc = f"{PACK_DESCRIPTIONS[pname]} Includes {len(entries)} curated skills such as {skill_names_preview}."

        lines = [
            "---",
            f"name: {pname}",
            "description: >-",
            f"  {desc}",
            "---",
            "",
            f"# {pname} ({len(entries)} Curated Skills)",
            "",
            PACK_DESCRIPTIONS[pname],
            "",
            "When working in this domain, read the most relevant `SKILL.md` path below using `read_file` before acting:",
            "",
            "| Curated Skill | Repo | Description | Local Path |",
            "| :--- | :--- | :--- | :--- |",
        ]
        for e in entries:
            short_desc = re.sub(r"\s+", " ", (e["description"] or "")).replace("|", "/").strip()[:110]
            lines.append(f"| `{e['curated_name']}` | `{e['repo']}` | {short_desc} | `{e['abs_path']}` |")

        (pdir / "SKILL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    print("Scanning repositories...", flush=True)
    items = discover_items()
    print(f"Discovered {len(items)} skills/agent specs.", flush=True)

    matched_by_pack, unmatched = match_curated_skills(items)
    total_matched = sum(len(v) for v in matched_by_pack.values())
    print(f"Matched {total_matched}/{CURATED_TARGET} curated skills ({len(unmatched)} unmatched).", flush=True)

    materialize_curated_packs(matched_by_pack)
    build_sqlite_db(items)
    write_catalog_files(items, matched_by_pack, unmatched)
    sync_antigravity_plugin(matched_by_pack)

    print(f"SQLite FTS5 DB : {DB_PATH}")
    print(f"Catalog JSON   : {CATALOG_JSON_PATH}")
    print(f"Catalog MD     : {CATALOG_MD_PATH}")
    print(f"Curated Packs  : {CURATED_PACKS_DIR}")
    print(f"Plugin Synced  : {PLUGIN_DIR}")
    if unmatched:
        print("\nUnmatched curated skills:")
        for u in unmatched:
            print(f"  - {u['pack']}: {u['curated_name']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
