#!/usr/bin/env python3
"""CLI and bilingual semantic PreInvocation auto-router for the Skills Vault."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import traceback
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("SKILLS_VAULT_DIR", Path.home() / "skills-vault"))
DB_PATH = VAULT_ROOT / "index" / "skills_catalog.db"
MANIFEST_PATH = VAULT_ROOT / "manifest.json"
CATALOG_JSON_PATH = VAULT_ROOT / "index" / "catalog.json"
RADAR_STATE_PATH = VAULT_ROOT / "knowledge-radar" / "sync_state.json"
RADAR_SCRIPT_PATH = VAULT_ROOT / "scripts" / "skill_radar.py"
HOOK_LOG_PATH = VAULT_ROOT / "logs" / "router_hook.log"
HOOK_STATE_DIR = Path("/tmp/skills-vault-hook-state")

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your", "you",
    "are", "was", "were", "will", "can", "could", "would", "should", "have",
    "has", "had", "how", "what", "when", "where", "why", "which", "who",
    "use", "using", "used", "make", "create", "build", "help", "please",
    "need", "want", "file", "files", "code", "system", "data",
    # Vietnamese & conversational stopwords (including false-friend collisions with English/CJK slugs)
    "toi", "minh", "ban", "cho", "voi", "cua", "nhung", "cac", "mot", "hai",
    "nay", "kia", "khi", "nao", "nhu", "the", "gi", "hay", "hoac", "va",
    "la", "duoc", "bi", "trong", "ngoai", "tren", "duoi", "ve", "tu", "den",
    "lam", "sao", "de", "ma", "thi", "roi", "nhe", "nha", "a", "oi", "da",
    "dang", "se", "co", "khong", "chua", "phai", "can", "muon", "giup",
    "xay", "dung", "tao", "viet", "chay", "kiem", "tra", "ok", "okay", "oke",
    "cam", "on", "hi", "hello", "hey", "thanks", "thank", "yes", "no",
    "coi", "thu", "theo", "chat", "mai", "khung", "xem", "hoc", "moi", "all",
    "nganh", "nguon", "thong", "tin", "lap", "luan", "chinh", "sua", "suy",
    "bo", "nhieu", "hon", "cung", "du", "kieu", "them", "het", "ca", "tat",
    "biet", "hoi", "tra", "loi", "hien", "tai", "phat", "qua", "ua", "con",
    "lay", "doc", "thanh", "moi", "nhat", "dung", "tot", "nhat", "cai", "nay",
    "giup", "viec", "giai", "thich", "neu", "thi", "vua", "xong", "nua",
    # Prevent Vietnamese -> English/tool slug false-friend collisions (e.g. tri->tri-form-r, hot->hot-reload)
    "tri", "hot", "sieu", "cap", "sau", "hon", "thuc", "te", "dai", "tra",
    "nen", "tang", "giong", "nhu", "xung", "dot", "loi", "ich", "tinh", "kha",
    "chien", "truong", "bo", "nao", "chuyen", "muc", "tieu", "phat", "trien",
    "rieng", "minh", "bay", "gio", "thuc", "hien", "du", "khac", "nhau",
}

TRIVIAL_TOKENS = {
    "ok", "okay", "oke", "okie", "yes", "no", "yep", "nope", "sure",
    "thanks", "thank", "you", "thx", "ty", "cam", "on", "ban", "hi", "hello",
    "hey", "chao", "xin", "alo", "continue", "tiep", "tuc", "next", "done",
    "good", "great", "nice", "tot", "duoc", "roi", "dong", "y", "uk", "uh",
    "um", "da", "vang", "nhe", "nha", "di", "ah", "oi", "bye",
}

TECH_SHORT_ALLOW = {
    "tdd", "sql", "rag", "mcp", "k8s", "ddd", "cqrs", "api", "cli", "pdf",
    "xlsx", "pptx", "docx", "dbt", "gcp", "gke", "aws", "ui", "ux", "ios",
    "rust", "go", "expo", "eval", "llm", "eda", "seo", "cro", "prd",
}

# Bilingual (ASCII-folded Vietnamese + domain aliases) -> English search expansion + pack hints
PHRASE_EXPANSIONS: list[tuple[str, list[str], list[str]]] = [
    ("research cong nghe", ["research", "framework", "architecture", "evals", "benchmark"], ["gh-deep-research", "gh-enterprise-architecture"]),
    ("cong cu moi", ["tool", "sdk", "cli", "mcp", "patterns", "architecture"], ["gh-multiagent-systems", "gh-enterprise-architecture"]),
    ("cong nghe moi", ["research", "last30days", "architecture", "transformers", "llm"], ["gh-deep-research", "gh-ai-ml-data-modalities"]),
    ("thu vien moi", ["python", "typescript", "scikit-learn", "transformers", "sdk"], ["gh-elite-coding", "gh-ai-ml-data-modalities"]),
    ("framework moi", ["architecture", "patterns", "react", "pytorch-lightning", "best"], ["gh-enterprise-architecture", "gh-ai-ml-data-modalities"]),
    # AI & Multi-Modality Data Specialist Routing (v3.1)
    ("du lieu anh", ["vision", "image", "dicom", "histolab", "pathml", "pytorch"], ["gh-ai-ml-data-modalities"]),
    ("thi giac may tinh", ["vision", "huggingface-vision-trainer", "pytorch-lightning", "image"], ["gh-ai-ml-data-modalities"]),
    ("xu ly anh", ["vision", "image", "dicom", "histolab", "pathml"], ["gh-ai-ml-data-modalities"]),
    ("xu ly ngon ngu", ["transformers", "trl", "huggingface-datasets", "llm", "sentence-transformers"], ["gh-ai-ml-data-modalities"]),
    ("du bao", ["timesfm", "forecasting", "aeon", "statsmodels", "time-series"], ["gh-ai-ml-data-modalities"]),
    ("chuoi thoi gian", ["timesfm", "aeon", "statsmodels", "timescaledb", "anomaly"], ["gh-ai-ml-data-modalities", "gh-fast-data-analytics"]),
    ("am thanh", ["voice", "speech", "audio", "neurokit2", "pytorch"], ["gh-ai-ml-data-modalities"]),
    ("giong noi", ["voice", "speech", "audio", "engineering-voice-ai"], ["gh-ai-ml-data-modalities"]),
    ("du lieu bang", ["scikit-learn", "shap", "pymc", "polars", "dask", "vaex"], ["gh-ai-ml-data-modalities", "gh-fast-data-analytics"]),
    ("do thi", ["torch-geometric", "networkx", "knowledge-graph", "graphify"], ["gh-ai-ml-data-modalities"]),
    ("da phuong thuc", ["multimodal", "pytorch-lightning", "transformers", "vision", "voice"], ["gh-ai-ml-data-modalities"]),
    ("tien xu ly du lieu", ["dask", "vaex", "huggingface-datasets", "remediation", "polars", "exploratory"], ["gh-ai-ml-data-modalities", "gh-deep-research"]),
    ("huan luyen mo hinh", ["pytorch-lightning", "trl-training", "huggingface-vision-trainer", "scikit-learn"], ["gh-ai-ml-data-modalities"]),
    ("fine tune", ["trl-training", "lora", "transformers", "huggingface-lora-space-builder"], ["gh-ai-ml-data-modalities"]),
    ("hoc sau", ["pytorch-lightning", "transformers", "torch-geometric", "stable-baselines3"], ["gh-ai-ml-data-modalities"]),
    ("hoc may", ["scikit-learn", "shap", "pymc", "scikit-survival", "umap-learn"], ["gh-ai-ml-data-modalities"]),
    ("khoa hoc du lieu", ["scikit-learn", "exploratory", "shap", "statsmodels", "dask"], ["gh-ai-ml-data-modalities", "gh-deep-research"]),
    ("y sinh", ["pydicom", "histolab", "pathml", "rdkit", "clinical"], ["gh-ai-ml-data-modalities", "gh-executive-council-healthcare-ops"]),
    # Academic Rank Ladder, NCKH, Enterprise Org & Security Radar (v3.0)
    ("nckh", ["scientific", "literature", "peer", "review", "claim", "evidence", "statistical"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("nghien cuu khoa hoc", ["scientific", "literature", "peer", "review", "hypogenic", "methodology"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("giao su", ["peer", "review", "scholar", "scientific", "boardroom", "methodology"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("pho giao su", ["peer", "review", "scholar", "scientific", "grant", "experimental"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("tien si", ["scholar", "scientific", "literature", "experimental", "claim", "evidence"], ["gh-deep-research"]),
    ("hoi dong khoa hoc", ["peer", "review", "scholar", "claim", "evidence", "boardroom"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("research gap", ["literature", "review", "openalex", "hypogenic", "claim", "evidence", "last30days"], ["gh-deep-research"]),
    ("luan an", ["scientific", "literature", "citation", "statistical", "peer", "review"], ["gh-deep-research"]),
    ("de tai", ["scientific", "literature", "methodology", "proposal", "grant"], ["gh-deep-research", "gh-executive-council-healthcare-ops"]),
    ("doanh nghiep", ["boardroom", "ceo", "cfo", "operations", "enterprise", "architecture", "governance"], ["gh-executive-council-healthcare-ops", "gh-business-finance-legal", "gh-enterprise-architecture"]),
    ("phong ban", ["boardroom", "operations", "capacity", "change", "management", "cfo", "cco"], ["gh-executive-council-healthcare-ops"]),
    ("quy trinh doanh nghiep", ["operations", "sop", "change", "management", "governance", "capacity"], ["gh-executive-council-healthcare-ops", "gh-enterprise-architecture"]),
    ("xung dot loi ich", ["boardroom", "cfo", "review", "strategy", "red", "team", "governance", "antitrust"], ["gh-executive-council-healthcare-ops", "gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("tinh kha thi", ["cfo", "advisor", "unit", "economics", "red", "team", "architecture", "feasibility"], ["gh-executive-council-healthcare-ops", "gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("dai tra", ["competitor", "profiling", "moat", "market", "landscapes", "strategy", "red", "team"], ["gh-growth-marketing-product", "gh-business-finance-legal"]),
    ("ma doc", ["security", "audit", "scanner", "prompt", "injection", "malware", "semgrep"], ["gh-enterprise-architecture", "gh-multiagent-systems"]),
    ("bao mat skill", ["security", "audit", "prompt", "injection", "scanner", "instruction"], ["gh-enterprise-architecture", "gh-multiagent-systems"]),
    ("prompt injection", ["prompt", "injection", "instruction", "security", "audit", "scanner"], ["gh-multiagent-systems", "gh-enterprise-architecture"]),
    ("skill moi", ["security", "audit", "skill", "radar", "research"], ["gh-enterprise-architecture", "gh-deep-research"]),
    ("tu dong hoc", ["last30days", "deep", "research", "continuous", "radar"], ["gh-deep-research", "gh-multiagent-systems"]),
    # Databases & Analytics
    ("co so du lieu", ["postgres", "database", "schema", "sql", "mongodb"], ["gh-fast-data-analytics"]),
    ("truy van", ["query", "sql", "optimization", "postgres", "elasticsearch"], ["gh-fast-data-analytics"]),
    ("toi uu", ["optimization", "optimizer", "performance", "tuning"], ["gh-fast-data-analytics", "gh-elite-coding"]),
    ("phan tich du lieu", ["analytics", "polars", "exploratory", "data", "dbt", "clickhouse"], ["gh-fast-data-analytics", "gh-deep-research"]),
    ("du lieu lon", ["clickhouse", "polars", "dbt", "data", "engineer"], ["gh-fast-data-analytics"]),
    ("tim kiem ngu nghia", ["semantic", "search", "pgvector", "vector", "hybrid", "elasticsearch"], ["gh-fast-data-analytics"]),
    ("tim kiem vector", ["vector", "pgvector", "semantic", "search"], ["gh-fast-data-analytics"]),
    ("bo nho dem", ["redis", "cache", "semantic"], ["gh-fast-data-analytics"]),
    ("thoi gian thuc", ["realtime", "timescaledb", "hypertable", "stream"], ["gh-fast-data-analytics"]),
    ("chuoi thoi gian", ["timescaledb", "hypertable", "hyperfunctions"], ["gh-fast-data-analytics"]),
    ("bang", ["table", "tables", "schema", "design"], ["gh-fast-data-analytics"]),

    # Multi-agent, Context, RAG
    ("da tac tu", ["multi", "agent", "patterns", "orchestration"], ["gh-multiagent-systems"]),
    ("multi agent", ["multi", "agent", "patterns", "langgraph", "crewai", "pydantic"], ["gh-multiagent-systems"]),
    ("nen context", ["context", "compression", "pruning", "optimization"], ["gh-multiagent-systems"]),
    ("quan ly context", ["context", "fundamentals", "compression", "filesystem"], ["gh-multiagent-systems"]),
    ("bo nho agent", ["memory", "systems", "context"], ["gh-multiagent-systems"]),
    ("danh gia llm", ["evaluation", "eval", "harness"], ["gh-multiagent-systems"]),
    ("bao mat prompt", ["prompt", "injection", "defense", "instruction", "security"], ["gh-multiagent-systems"]),
    ("chi phi llm", ["cost", "optimizer", "token", "budgeting"], ["gh-multiagent-systems"]),

    # Enterprise Architecture & Security
    ("kien truc", ["architecture", "patterns", "c4", "domain", "microservices", "diagram"], ["gh-enterprise-architecture", "gh-product-ui-writing"]),
    ("he thong phan tan", ["microservices", "saga", "event", "sourcing", "cqrs", "distributed"], ["gh-enterprise-architecture"]),
    ("bao mat", ["security", "audit", "semgrep", "policies", "sharp", "edges"], ["gh-enterprise-architecture"]),
    ("kiem toan bao mat", ["security", "audit", "semgrep", "ossfuzz"], ["gh-enterprise-architecture"]),
    ("trien khai", ["deployment", "pipeline", "kubernetes", "docker", "terraform", "cloudflare"], ["gh-enterprise-architecture"]),
    ("ha tang", ["terraform", "kubernetes", "aws", "cloudflare", "cloud"], ["gh-enterprise-architecture"]),
    ("thiet ke api", ["api", "design", "principles", "graphql", "grpc"], ["gh-enterprise-architecture", "gh-elite-coding"]),

    # Elite Coding, QA, Refactoring
    ("kiem thu", ["test", "tdd", "testing", "webapp", "verification"], ["gh-elite-coding"]),
    ("sua loi", ["debugging", "systematic", "error", "recovery", "trace"], ["gh-elite-coding"]),
    ("tai cau truc", ["refactor", "simplification", "improve", "architecture"], ["gh-elite-coding", "gh-enterprise-architecture"]),
    ("review code", ["code", "review", "gstack", "requesting", "receiving"], ["gh-elite-coding"]),
    ("danh gia code", ["code", "review", "devex", "karpathy"], ["gh-elite-coding"]),
    ("hieu nang", ["performance", "optimization", "profiling"], ["gh-elite-coding"]),
    ("lap ke hoach", ["writing", "plans", "executing", "brainstorming", "spec"], ["gh-elite-coding"]),
    ("tai lieu", ["pdf", "docx", "xlsx", "pptx", "literature", "documentation"], ["gh-elite-coding", "gh-deep-research"]),

    # Deep Research & Scientific Papers
    ("bai bao", ["paper", "orchestra", "writing", "scientific", "literature"], ["gh-deep-research"]),
    ("paper", ["paper", "orchestra", "autoraters", "scientific", "writing", "bench"], ["gh-deep-research"]),
    ("khoa hoc", ["scientific", "writing", "visualization", "literature", "research"], ["gh-deep-research"]),
    ("trich dan", ["citation", "citations", "verify", "management", "claim", "evidence"], ["gh-deep-research"]),
    ("tong quan tai lieu", ["literature", "review", "openalex", "papers", "scholar"], ["gh-deep-research"]),
    ("review tai lieu", ["literature", "review", "scholar", "peer", "research"], ["gh-deep-research"]),
    ("thong ke", ["statistical", "analysis", "statistics", "exploratory"], ["gh-deep-research"]),
    ("bieu do", ["matplotlib", "plotting", "visualization", "diagram"], ["gh-deep-research", "gh-product-ui-writing"]),
    ("nghien cuu", ["research", "deep", "literature", "hypogenic", "last30days"], ["gh-deep-research"]),
    ("phan bien", ["peer", "review", "claim", "evidence", "audit", "scholar"], ["gh-deep-research"]),

    # UI/UX, Mobile, Diagrams, Writing
    ("giao dien", ["ui", "ux", "design", "frontend", "taste", "impeccable", "styling"], ["gh-product-ui-writing"]),
    ("thiet ke web", ["ui", "ux", "design", "frontend", "taste", "impeccable"], ["gh-product-ui-writing"]),
    ("ung dung di dong", ["expo", "react", "native", "flutter", "ios", "mobile"], ["gh-product-ui-writing"]),
    ("chuyen dong", ["animate", "animation", "emil", "expo"], ["gh-product-ui-writing"]),
    ("hieu ung", ["animation", "animate", "emil", "ui"], ["gh-product-ui-writing"]),
    ("so do", ["diagram", "mermaid", "c4", "architecture"], ["gh-product-ui-writing", "gh-enterprise-architecture"]),
    ("thuyet trinh", ["slides", "frontend", "pptx"], ["gh-product-ui-writing", "gh-elite-coding"]),
    ("viet van", ["humanizer", "writing", "guidelines", "content"], ["gh-product-ui-writing"]),
    ("tu nhien hon", ["humanizer", "content", "writing"], ["gh-product-ui-writing"]),

    # Google, Gemini, Firebase, GCP, Rust
    ("google cloud", ["gcp", "cloud", "run", "gke", "bigquery", "always", "verify"], ["gh-google-antigravity"]),
    ("antigravity", ["agystack", "agents", "cli", "mantis"], ["gh-google-antigravity"]),
    ("giong noi", ["live", "api", "bidirectional", "streaming", "gemini"], ["gh-google-antigravity", "gh-multiagent-systems"]),

    # Multi-Industry Business, Finance, Investing, Legal & Medical
    ("tai chinh", ["equity", "portfolio", "valuation", "capital", "financial", "risk", "stripe"], ["gh-business-finance-legal"]),
    ("dau tu", ["equity", "portfolio", "fundamental", "underwriting", "investment", "backtest"], ["gh-business-finance-legal"]),
    ("phap ly", ["legal", "anti", "trust", "governance", "compliance", "contract", "agreement"], ["gh-business-finance-legal"]),
    ("dinh gia", ["valuation", "equity", "underwriting", "capital", "pricing"], ["gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("y te", ["medical", "clinical", "bio", "healthcare"], ["gh-business-finance-legal", "gh-deep-research"]),
    ("phan tich da chieu", ["research", "competitors", "risk", "economics", "audit", "strategy"], ["gh-deep-research", "gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("nghien cuu nganh", ["market", "competitors", "landscapes", "moat", "research", "reports"], ["gh-deep-research", "gh-business-finance-legal", "gh-growth-marketing-product"]),

    # Growth, Marketing, SEO, CRO & Product Strategy
    ("tang truong", ["growth", "cro", "loops", "seo", "pricing", "ab", "testing"], ["gh-growth-marketing-product"]),
    ("tiep thi", ["marketing", "copywriting", "content", "seo", "cro", "launch"], ["gh-growth-marketing-product"]),
    ("san pham", ["product", "prd", "roadmap", "prioritization", "stories", "launch"], ["gh-growth-marketing-product"]),
    ("doi thu", ["competitor", "competitors", "profiling", "moat", "landscapes"], ["gh-growth-marketing-product", "gh-business-finance-legal"]),

    # Systems Architecture, E-Commerce, Master Plan & Cross-Platform Research
    ("he thong", ["architecture", "system", "design", "patterns", "microservices"], ["gh-enterprise-architecture"]),
    ("thuong mai dien tu", ["ecommerce", "architecture", "microservices", "stripe", "pricing", "cro"], ["gh-enterprise-architecture", "gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("chiu tai", ["scalability", "performance", "kubernetes", "redis", "clickhouse", "architecture"], ["gh-enterprise-architecture", "gh-fast-data-analytics"]),
    ("master plan", ["writing", "plans", "architecture", "strategy", "roadmap", "research"], ["gh-elite-coding", "gh-deep-research", "gh-growth-marketing-product"]),
    ("da nen tang", ["research", "agent", "reach", "last30days", "expo", "flutter"], ["gh-deep-research", "gh-product-ui-writing"]),
    ("nguon uy tin", ["verify", "citations", "claim", "evidence", "deep", "research", "framework"], ["gh-deep-research"]),
    ("lap luan", ["meta", "research", "deep", "research", "framework", "strategy", "red", "team"], ["gh-deep-research", "gh-growth-marketing-product"]),
    ("website", ["ui", "ux", "pro", "max", "design", "frontend", "impeccable"], ["gh-product-ui-writing"]),
    ("thi truong", ["market", "research", "reports", "competitor", "landscapes"], ["gh-deep-research", "gh-business-finance-legal", "gh-growth-marketing-product"]),
    ("ung dung", ["llm", "app", "patterns", "architecture", "frontend", "design"], ["gh-multiagent-systems", "gh-product-ui-writing"]),
    ("hoi dong", ["boardroom", "ceo-advisor", "cfo-advisor", "review", "specialized-master-plan-architect"], ["gh-executive-council-healthcare-ops"]),
    ("chuyen gia", ["advisor", "review", "boardroom", "specialized-master-plan-architect"], ["gh-executive-council-healthcare-ops", "gh-business-finance-legal"]),
    ("phan bien", ["red-team", "review", "audit", "specialized-master-plan-architect", "pre-mortem"], ["gh-executive-council-healthcare-ops", "gh-growth-marketing-product"]),
    ("phan tang nghiep vu", ["master-plan", "boardroom", "enterprise", "operations", "domain", "architecture"], ["gh-executive-council-healthcare-ops", "gh-enterprise-architecture"]),
    ("nghiep vu", ["operations", "domain", "workflow", "requirements", "business-operations"], ["gh-executive-council-healthcare-ops", "gh-enterprise-architecture"]),
    ("benh vien", ["clinical", "hipaa", "telehealth", "pharmacovigilance", "health"], ["gh-executive-council-healthcare-ops"]),
    ("lam sang", ["clinical", "trial", "pharmacovigilance", "drug", "decision-support"], ["gh-executive-council-healthcare-ops"]),
    ("van hanh", ["operations", "capacity", "change-management", "boardroom", "sre"], ["gh-executive-council-healthcare-ops", "gh-enterprise-architecture"]),
    ("chuoi cung ung", ["capacity", "operations", "planner", "logistics", "business-operations"], ["gh-executive-council-healthcare-ops"]),
]

SINGLE_WORD_EXPANSIONS: dict[str, tuple[list[str], list[str]]] = {
    "postgres": (["postgres", "postgresql", "pgvector", "supabase", "timescaledb"], ["gh-fast-data-analytics"]),
    "postgresql": (["postgres", "pgvector", "supabase", "timescaledb"], ["gh-fast-data-analytics"]),
    "pgvector": (["pgvector", "semantic", "search", "vector"], ["gh-fast-data-analytics"]),
    "timescale": (["timescaledb", "hypertable", "hyperfunctions"], ["gh-fast-data-analytics"]),
    "timescaledb": (["timescaledb", "hypertable", "hyperfunctions"], ["gh-fast-data-analytics"]),
    "clickhouse": (["clickhouse", "chdb", "sql", "advisor"], ["gh-fast-data-analytics"]),
    "elastic": (["elasticsearch", "kibana", "esql"], ["gh-fast-data-analytics"]),
    "elasticsearch": (["elasticsearch", "kibana", "esql", "relevance"], ["gh-fast-data-analytics"]),
    "mongodb": (["mongodb", "atlas", "schema", "query"], ["gh-fast-data-analytics"]),
    "redis": (["redis", "cache", "semantic", "search"], ["gh-fast-data-analytics"]),
    "dbt": (["dbt", "information", "schema"], ["gh-fast-data-analytics"]),
    "supabase": (["supabase", "postgres"], ["gh-fast-data-analytics"]),
    "neon": (["neon", "realtime", "functions"], ["gh-fast-data-analytics"]),
    "polars": (["polars", "dataframe", "data"], ["gh-fast-data-analytics"]),
    "langgraph": (["langgraph", "multi", "agent", "orchestration"], ["gh-multiagent-systems"]),
    "langchain": (["langchain", "agent", "rag", "llm"], ["gh-multiagent-systems"]),
    "pydantic": (["pydantic", "harness", "agents"], ["gh-multiagent-systems"]),
    "crewai": (["crewai", "crew", "multi", "agent"], ["gh-multiagent-systems"]),
    "rag": (["rag", "retrieval", "vector", "search", "enterprise"], ["gh-multiagent-systems"]),
    "mcp": (["mcp", "builder", "tools", "connect"], ["gh-multiagent-systems"]),
    "agent": (["agent", "multi", "design", "orchestration"], ["gh-multiagent-systems"]),
    "agents": (["agent", "multi", "patterns", "orchestration"], ["gh-multiagent-systems"]),
    "terraform": (["terraform", "stacks", "policy", "style"], ["gh-enterprise-architecture"]),
    "kubernetes": (["kubernetes", "k8s", "security", "architect"], ["gh-enterprise-architecture"]),
    "k8s": (["k8s", "kubernetes", "security", "gke"], ["gh-enterprise-architecture", "gh-google-antigravity"]),
    "docker": (["docker", "patterns", "deployment"], ["gh-enterprise-architecture"]),
    "cloudflare": (["cloudflare", "workers", "profiling", "security"], ["gh-enterprise-architecture"]),
    "semgrep": (["semgrep", "security", "audit"], ["gh-enterprise-architecture"]),
    "graphql": (["graphql", "architect", "api"], ["gh-enterprise-architecture"]),
    "grpc": (["grpc", "golang", "api"], ["gh-enterprise-architecture"]),
    "ddd": (["domain", "driven", "design"], ["gh-enterprise-architecture"]),
    "cqrs": (["cqrs", "event", "sourcing", "projection"], ["gh-enterprise-architecture"]),
    "tdd": (["tdd", "test", "driven", "development"], ["gh-elite-coding"]),
    "debug": (["debugging", "systematic", "error", "recovery", "trace"], ["gh-elite-coding"]),
    "refactor": (["refactor", "safe", "simplification", "architecture"], ["gh-elite-coding", "gh-enterprise-architecture"]),
    "react": (["react", "vercel", "composition", "native"], ["gh-elite-coding", "gh-product-ui-writing"]),
    "nextjs": (["react", "vercel", "best", "practices"], ["gh-elite-coding"]),
    "python": (["python", "performance", "optimization"], ["gh-elite-coding"]),
    "typescript": (["setup", "ts", "deep", "modules"], ["gh-elite-coding"]),
    "git": (["commit", "caveman", "handoff"], ["gh-elite-coding"]),
    "flutter": (["flutter", "responsive", "routing", "widget"], ["gh-product-ui-writing"]),
    "expo": (["expo", "native", "animation", "router"], ["gh-product-ui-writing"]),
    "animation": (["animation", "animate", "emil", "expo"], ["gh-product-ui-writing"]),
    "mermaid": (["mermaid", "diagram", "markdown"], ["gh-product-ui-writing"]),
    "diagram": (["diagram", "design", "mermaid", "c4"], ["gh-product-ui-writing", "gh-enterprise-architecture"]),
    "slides": (["slides", "frontend", "pptx"], ["gh-product-ui-writing"]),
    "ui": (["ui", "ux", "pro", "max", "taste", "impeccable", "design"], ["gh-product-ui-writing"]),
    "ux": (["ui", "ux", "pro", "max", "taste", "design"], ["gh-product-ui-writing"]),
    "frontend": (["frontend", "design", "taste", "ui", "impeccable"], ["gh-product-ui-writing"]),
    "humanize": (["humanizer", "content", "writing"], ["gh-product-ui-writing"]),
    "humanizer": (["humanizer", "content"], ["gh-product-ui-writing"]),
    "gemini": (["gemini", "api", "live", "deep", "research"], ["gh-google-antigravity", "gh-deep-research"]),
    "firebase": (["firebase", "firestore", "analytics", "logic"], ["gh-google-antigravity"]),
    "gcp": (["gcp", "cloud", "run", "gke", "bigquery"], ["gh-google-antigravity"]),
    "bigquery": (["bigquery", "observability"], ["gh-google-antigravity"]),
    "rust": (["rust", "migrate", "unsafe"], ["gh-google-antigravity"]),
    "matplotlib": (["matplotlib", "plotting", "visualization"], ["gh-deep-research"]),
    "citation": (["citation", "citations", "verify", "management"], ["gh-deep-research"]),
    "citations": (["citation", "citations", "verify", "management"], ["gh-deep-research"]),
    "latex": (["paper", "scientific", "writing"], ["gh-deep-research"]),
    "finance": (["equity", "portfolio", "capital", "underwriting", "risk", "stripe"], ["gh-business-finance-legal"]),
    "investing": (["equity", "portfolio", "investment", "underwriting", "backtest"], ["gh-business-finance-legal"]),
    "valuation": (["equity", "underwriting", "capital", "moat", "economics"], ["gh-business-finance-legal"]),
    "legal": (["anti", "trust", "governance", "credit", "agreement", "cross", "border"], ["gh-business-finance-legal"]),
    "compliance": (["governance", "anti", "trust", "security", "audit"], ["gh-business-finance-legal", "gh-enterprise-architecture"]),
    "medical": (["scientific", "bio", "clinical", "research"], ["gh-business-finance-legal", "gh-deep-research"]),
    "fintech": (["stripe", "pay", "metronome", "capital", "credit"], ["gh-business-finance-legal"]),
    "stripe": (["stripe", "pay", "apps", "metronome", "best", "practices"], ["gh-business-finance-legal"]),
    "luat": (["governance", "anti", "trust", "agreement", "compliance"], ["gh-business-finance-legal"]),
    "marketing": (["marketing", "seo", "cro", "copywriting", "content", "launch"], ["gh-growth-marketing-product"]),
    "growth": (["cro", "loops", "seo", "pricing", "onboarding", "churn"], ["gh-growth-marketing-product"]),
    "seo": (["ai", "seo", "programmatic", "content", "link"], ["gh-growth-marketing-product"]),
    "cro": (["cro", "ab", "testing", "conversion", "copywriting"], ["gh-growth-marketing-product"]),
    "pricing": (["pricing", "offers", "economics", "paywalls"], ["gh-growth-marketing-product"]),
    "copywriting": (["copywriting", "copy", "editing", "marketing", "psychology"], ["gh-growth-marketing-product"]),
    "product": (["product", "prd", "roadmap", "prioritization", "stories"], ["gh-growth-marketing-product"]),
    "prd": (["create", "prd", "roadmap", "red", "team", "stories"], ["gh-growth-marketing-product"]),
    "launch": (["launch", "product", "marketing", "pricing", "onboarding"], ["gh-growth-marketing-product"]),
    "competitor": (["competitor", "competitors", "profiling", "moat", "landscapes"], ["gh-growth-marketing-product", "gh-business-finance-legal"]),
    "boardroom": (["boardroom", "ceo-advisor", "cfo-advisor", "caio-review", "cfo-review"], ["gh-executive-council-healthcare-ops"]),
    "council": (["boardroom", "review", "advisor", "specialized-master-plan-architect"], ["gh-executive-council-healthcare-ops"]),
    "ceo": (["ceo-advisor", "boardroom", "board-deck-builder", "business-investment-advisor"], ["gh-executive-council-healthcare-ops"]),
    "cfo": (["cfo-advisor", "cfo-review", "business-investment-advisor", "financial"], ["gh-executive-council-healthcare-ops", "gh-business-finance-legal"]),
    "clinical": (["clinical", "pharmacovigilance", "drug", "510k", "hipaa"], ["gh-executive-council-healthcare-ops"]),
    "hipaa": (["auditing-hipaa-compliance", "clinical", "telehealth", "adverse-event"], ["gh-executive-council-healthcare-ops"]),
    "healthcare": (["clinical", "hipaa", "telehealth", "health-economics", "health-insurance"], ["gh-executive-council-healthcare-ops"]),
    "operations": (["business-operations-skills", "capacity-planner", "change-management", "boardroom"], ["gh-executive-council-healthcare-ops"]),
    "q1": (["scientific", "peer", "review", "literature", "claim", "evidence"], ["gh-deep-research"]),
    "malware": (["security", "audit", "scanner", "semgrep", "prompt"], ["gh-enterprise-architecture"]),
    "scanner": (["security", "audit", "semgrep", "prompt", "injection"], ["gh-enterprise-architecture"]),
    "radar": (["last30days", "research", "security", "audit"], ["gh-deep-research", "gh-enterprise-architecture"]),
    "vision": (["huggingface-vision-trainer", "pytorch-lightning", "pydicom", "histolab"], ["gh-ai-ml-data-modalities"]),
    "nlp": (["transformers", "trl-training", "train-sentence-transformers", "huggingface-datasets"], ["gh-ai-ml-data-modalities"]),
    "timeseries": (["timesfm-forecasting", "aeon", "statsmodels", "elasticsearch-anomaly-detection"], ["gh-ai-ml-data-modalities"]),
    "forecasting": (["timesfm-forecasting", "aeon", "statsmodels"], ["gh-ai-ml-data-modalities"]),
    "forecast": (["timesfm-forecasting", "aeon", "statsmodels"], ["gh-ai-ml-data-modalities"]),
    "tabular": (["scikit-learn", "shap", "pymc", "scikit-survival", "dask", "vaex"], ["gh-ai-ml-data-modalities"]),
    "sklearn": (["scikit-learn", "shap", "umap-learn", "scikit-survival"], ["gh-ai-ml-data-modalities"]),
    "pytorch": (["pytorch-lightning", "torch-geometric", "transformers"], ["gh-ai-ml-data-modalities"]),
    "gnn": (["torch-geometric", "networkx", "engineering-knowledge-graph-engineer"], ["gh-ai-ml-data-modalities"]),
    "multimodal": (["pytorch-lightning", "transformers", "engineering-voice-ai-integration-engineer"], ["gh-ai-ml-data-modalities"]),
    "dicom": (["pydicom", "imaging-data-commons", "histolab", "pathml"], ["gh-ai-ml-data-modalities", "gh-executive-council-healthcare-ops"]),
    "geospatial": (["geopandas", "gis-geoai-ml-engineer", "zarr-python"], ["gh-ai-ml-data-modalities"]),
    "shap": (["shap", "scikit-learn", "pymc"], ["gh-ai-ml-data-modalities"]),
    "bayesian": (["pymc", "statsmodels", "uncertainty-and-units"], ["gh-ai-ml-data-modalities"]),
    "anomaly": (["elasticsearch-anomaly-detection", "aeon", "statsmodels"], ["gh-ai-ml-data-modalities"]),
    "transformers": (["transformers", "train-sentence-transformers", "trl-training"], ["gh-ai-ml-data-modalities"]),
    "lora": (["trl-training", "huggingface-lora-space-builder", "engineering-llm-post-training-engineer"], ["gh-ai-ml-data-modalities"]),
    "trl": (["trl-training", "transformers", "huggingface-datasets"], ["gh-ai-ml-data-modalities"]),
}


def fold_vietnamese(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", ascii_text).strip().lower()


def extract_query_terms(raw_query: str) -> tuple[list[str], list[str], set[str]]:
    """Return (primary_terms, expanded_terms, inferred_packs)."""
    folded = fold_vietnamese(raw_query)
    clean_folded = re.sub(r"[^a-z0-9_+\s-]", " ", folded)
    raw_tokens = re.findall(r"[a-z0-9_]+", clean_folded.replace("-", " "))

    primary: list[str] = []
    seen_primary: set[str] = set()
    for tok in raw_tokens:
        if tok in STOPWORDS:
            continue
        if len(tok) < 2 and tok not in TECH_SHORT_ALLOW:
            continue
        if len(tok) == 2 and tok not in TECH_SHORT_ALLOW and not tok.isdigit():
            continue
        if tok not in seen_primary:
            seen_primary.add(tok)
            primary.append(tok)

    expanded: list[str] = list(primary)
    seen_exp: set[str] = set(primary)
    inferred_packs: set[str] = set()

    padded_folded = f" {re.sub(r'[^a-z0-9]+', ' ', folded)} "
    for phrase, terms, packs in PHRASE_EXPANSIONS:
        if f" {phrase} " in padded_folded:
            inferred_packs.update(packs)
            for t in terms:
                if t not in seen_exp:
                    seen_exp.add(t)
                    expanded.append(t)

    for tok in primary:
        if tok in SINGLE_WORD_EXPANSIONS:
            terms, packs = SINGLE_WORD_EXPANSIONS[tok]
            inferred_packs.update(packs)
            for t in terms:
                if t not in seen_exp:
                    seen_exp.add(t)
                    expanded.append(t)

    return primary, expanded, inferred_packs


def _open_db() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Catalog DB not found at {DB_PATH}. Run build_catalog.py first.")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=3.0)
    conn.row_factory = sqlite3.Row
    return conn


CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")


def search_skills(
    query: str,
    pack: str | None = None,
    curated_only: bool = False,
    limit: int = 8,
    route_mode: bool = False,
) -> tuple[list[dict], set[str]]:
    primary, expanded, inferred_packs = extract_query_terms(query)
    if not expanded:
        return [], inferred_packs

    # Cap FTS OR terms to keep SQLite query super fast (<15ms)
    fts_terms = expanded[:24]
    match_expr = " OR ".join(f'"{t}"' for t in fts_terms)

    where_clauses = ["skills_fts MATCH ?"]
    params: list[object] = [match_expr]
    if pack:
        where_clauses.append("s.pack = ?")
        params.append(pack)
    if curated_only:
        where_clauses.append("s.is_curated = 1")

    sql = f"""
        SELECT
            s.id, s.slug, s.name, s.repo, s.kind, s.pack, s.is_curated,
            s.description, s.keywords, s.rel_path, s.abs_path,
            bm25(skills_fts, 10.0, 8.0, 4.0, 5.0, 6.0, 1.0) AS rank
        FROM skills_fts
        JOIN skills s ON s.id = skills_fts.rowid
        WHERE {' AND '.join(where_clauses)}
        ORDER BY rank ASC
        LIMIT 120
    """

    conn = _open_db()
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    primary_set = set(primary)
    expanded_set = set(expanded)
    aggregators = {
        "sickn33/agentic-awesome-skills",
        "VoltAgent/awesome-agent-skills",
        "ComposioHQ/awesome-claude-skills",
        "LeoYeAI/agent-master-skills",
        "seb1n/awesome-ai-agent-skills",
        "dipakkr/awesome-agent-skills",
        "libukai/awesome-agent-skills",
    }

    scored: list[dict] = []
    for row in rows:
        base_bm25 = max(0.1, -float(row["rank"]))
        slug = row["slug"] or ""
        raw_name = row["name"] or ""
        raw_desc = row["description"] or ""
        name = raw_name.lower()
        desc = raw_desc.lower()
        row_pack = row["pack"] or ""
        is_curated = int(row["is_curated"] or 0)
        repo_name = row["repo"]

        if route_mode:
            rel_lower = "/" + (row["rel_path"] or "").lower()
            if any(
                seg in rel_lower
                for seg in (
                    "/docs/es/", "/docs/ja/", "/docs/zh/", "/docs/zh-cn/", "/docs/zh-tw/",
                    "/docs/ko/", "/docs/pt/", "/docs/pt-br/", "/docs/fr/", "/docs/de/",
                    "/i18n/", "/evals/", "/test_skills/", "/tests/", "/fixtures/",
                )
            ):
                continue
            if CJK_RE.search(raw_name) or CJK_RE.search(raw_desc):
                continue
            if not is_curated and repo_name in aggregators:
                continue
            if not is_curated and len(slug) <= 4:
                continue

        slug_tokens = set(re.findall(r"[a-z0-9]+", slug))
        name_tokens = set(re.findall(r"[a-z0-9]+", name))
        desc_tokens = set(re.findall(r"[a-z0-9]+", desc))

        exact_primary_slug = len(primary_set & slug_tokens)
        exact_primary_desc = len(primary_set & desc_tokens)
        exp_slug_hits = len(expanded_set & (slug_tokens | name_tokens))
        long_primary_slug = len({t for t in primary_set if len(t) >= 4} & slug_tokens)
        all_field_exp_hits = len(expanded_set & (slug_tokens | name_tokens | desc_tokens))

        if route_mode and not is_curated:
            # Drop single-word false-friend accidents (e.g., short token hitting unrelated repo doc)
            if long_primary_slug == 0 and exp_slug_hits < 2 and all_field_exp_hits < 3:
                continue

        score = base_bm25
        score += exact_primary_slug * 6.0
        score += exact_primary_desc * 1.5
        score += exp_slug_hits * 2.5

        if slug.replace("-", " ") in fold_vietnamese(query):
            score += 12.0
        if is_curated:
            score *= 1.65
        if row_pack and row_pack in inferred_packs:
            score *= 1.35
        if repo_name not in aggregators:
            score *= 1.08

        scored.append(
            {
                "id": row["id"],
                "slug": slug,
                "name": raw_name,
                "repo": repo_name,
                "kind": row["kind"],
                "pack": row_pack,
                "is_curated": bool(is_curated),
                "description": raw_desc,
                "abs_path": row["abs_path"],
                "rel_path": row["rel_path"],
                "score": round(score, 3),
            }
        )

    if route_mode:
        curated_hits = [r for r in scored if r["is_curated"] and r["score"] >= 12.0]
        if len(curated_hits) >= 2:
            top_c = max(r["score"] for r in curated_hits)
            scored = [
                r
                for r in scored
                if r["is_curated"] or r["score"] >= top_c * 0.55
            ]

    scored.sort(key=lambda r: (-r["score"], -int(r["is_curated"]), r["slug"]))

    deduped: list[dict] = []
    seen_slugs: set[str] = set()
    for item in scored:
        key = item["slug"]
        if key in seen_slugs:
            continue
        seen_slugs.add(key)
        deduped.append(item)
        if len(deduped) >= limit:
            break

    return deduped, inferred_packs


def cmd_stats(_args: argparse.Namespace) -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    catalog = json.loads(CATALOG_JSON_PATH.read_text(encoding="utf-8")) if CATALOG_JSON_PATH.exists() else {}

    conn = _open_db()
    try:
        total_indexed = conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
        curated_indexed = conn.execute("SELECT COUNT(*) FROM skills WHERE is_curated = 1").fetchone()[0]
        by_pack = conn.execute(
            "SELECT pack, COUNT(*) AS cnt FROM skills WHERE is_curated = 1 GROUP BY pack ORDER BY pack"
        ).fetchall()
    finally:
        conn.close()

    curated_target = catalog.get("curated_target", "?")
    print(f"Vault Root     : {VAULT_ROOT}")
    print(f"Cloned Repos   : {manifest.get('ok_count', '?')}/{manifest.get('total_repos', '?')}")
    print(f"Indexed Skills : {total_indexed}")
    print(f"Curated Matched: {curated_indexed}/{curated_target}")
    if catalog.get("unmatched_curated"):
        print(f"Unmatched      : {len(catalog['unmatched_curated'])}")
    print("\nCurated Packs:")
    for row in by_pack:
        print(f"  - {row['pack']:<28} {row['cnt']} skills")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    results, packs = search_skills(
        args.query,
        pack=args.pack,
        curated_only=args.curated_only,
        limit=args.limit,
    )
    if args.json:
        print(json.dumps({"query": args.query, "inferred_packs": sorted(packs), "results": results}, indent=2))
        return 0

    if not results:
        print("No matching skills found.")
        return 0

    if packs:
        print(f"Inferred packs: {', '.join(sorted(packs))}")
    for idx, item in enumerate(results, 1):
        badge = f"[{item['pack']}]" if item["pack"] else f"[{item['repo']}]"
        star = "*" if item["is_curated"] else " "
        desc = (item["description"] or "").replace("\n", " ")[:120]
        print(f"{idx}. {star} {item['slug']} {badge} (score={item['score']})")
        print(f"     {desc}")
        print(f"     {item['abs_path']}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    conn = _open_db()
    try:
        row = conn.execute(
            "SELECT * FROM skills WHERE slug = ? ORDER BY is_curated DESC LIMIT 1",
            (args.name.lower().strip(),),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        results, _ = search_skills(args.name, limit=1)
        if not results:
            print(f"Skill '{args.name}' not found.", file=sys.stderr)
            return 1
        target_path = Path(results[0]["abs_path"])
    else:
        target_path = Path(row["abs_path"])

    print(f"# Path: {target_path}\n")
    print(target_path.read_text(encoding="utf-8", errors="replace"))
    return 0


def _log_hook_error(err: str) -> None:
    try:
        HOOK_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with HOOK_LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(err + "\n---\n")
    except Exception:
        pass


def _is_trivial_prompt(text: str) -> bool:
    folded = fold_vietnamese(text)
    stripped = re.sub(r"[^a-z0-9\s]", " ", folded)
    tokens = [t for t in stripped.split() if t]
    if not tokens:
        return True
    if all(t in TRIVIAL_TOKENS for t in tokens):
        return True
    if len(" ".join(tokens)) < 6 and not any(t in TECH_SHORT_ALLOW for t in tokens):
        return True
    return False


def cmd_route(args: argparse.Namespace) -> int:
    if not args.hook:
        print("Use --hook with stdin JSON payload.", file=sys.stderr)
        return 1

    try:
        raw_stdin = sys.stdin.read()
        if not raw_stdin.strip():
            print("{}")
            return 0
        payload = json.loads(raw_stdin)

        last_input = (payload.get("lastUserInput") or "").strip()
        if not last_input or _is_trivial_prompt(last_input):
            print("{}")
            return 0

        conv_id = str(payload.get("conversationId") or "default")
        safe_conv = re.sub(r"[^a-zA-Z0-9_.-]", "_", conv_id)[:80]
        initial_steps = payload.get("initialNumSteps")
        prompt_hash = hashlib.sha256(last_input.encode("utf-8")).hexdigest()[:16]
        turn_key = f"{initial_steps}:{prompt_hash}" if initial_steps is not None else prompt_hash

        HOOK_STATE_DIR.mkdir(parents=True, exist_ok=True)
        state_file = HOOK_STATE_DIR / f"{safe_conv}.json"
        is_first_turn = not state_file.exists()
        prev: dict = {}
        if state_file.exists():
            try:
                prev = json.loads(state_file.read_text(encoding="utf-8"))
                if prev.get("last_turn_key") == turn_key:
                    print("{}")
                    return 0
            except Exception:
                prev = {}

        # Run staleness check on EVERY active chat (both existing/old and brand-new)
        radar_state: dict = {}
        age_s = 999999.0
        radar_checked_at = ""
        if RADAR_STATE_PATH.exists():
            try:
                radar_state = json.loads(RADAR_STATE_PATH.read_text(encoding="utf-8"))
                radar_checked_at = radar_state.get("checked_at") or ""
                if radar_checked_at:
                    dt = datetime.fromisoformat(radar_checked_at.replace("Z", "+00:00"))
                    age_s = (datetime.now(timezone.utc) - dt).total_seconds()
            except Exception:
                pass
        if age_s > 24 * 3600 and RADAR_SCRIPT_PATH.exists():
            try:
                subprocess.Popen(
                    [sys.executable, str(RADAR_SCRIPT_PATH), "radar", "--background-refresh"],
                    start_new_session=True,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except Exception:
                pass

        radar_banner_lines: list[str] = []
        if is_first_turn or (radar_checked_at and radar_checked_at != prev.get("last_radar_checked_at")):
            repos_n = radar_state.get("repo_count", "73")
            curated_n = radar_state.get("curated_count", "407")
            sec_v = radar_state.get("gateway_security_verdict", "PENDING")
            papers_n = int(radar_state.get("papers_count") or 0)
            trends_n = int(radar_state.get("trends_count") or 0)
            age_label = f"{int(age_s // 3600)}h ago" if age_s < 900000 else "refreshing"
            radar_banner_lines.append(
                f"[Vault Auto-Radar: {repos_n} repos | {curated_n} curated | security={sec_v} | papers={papers_n} | trends={trends_n} | synced={age_label}]"
            )
            if papers_n > 0 or trends_n > 0:
                radar_banner_lines.append(f"Daily Trend Digest: {VAULT_ROOT / 'knowledge-radar' / 'DAILY_DIGEST.md'}")

        results, inferred_packs = search_skills(last_input, limit=5, route_mode=True)
        if not results or results[0]["score"] < 10.0:
            print("{}")
            return 0

        # Keep results whose score is meaningful relative to top hit
        top_score = results[0]["score"]
        filtered = [r for r in results if r["score"] >= max(8.0, top_score * 0.45)][:5]
        if not filtered:
            print("{}")
            return 0

        state_file.write_text(
            json.dumps({"last_turn_key": turn_key, "last_radar_checked_at": radar_checked_at}),
            encoding="utf-8",
        )

        packs_list = sorted({r["pack"] for r in filtered if r["pack"]} | inferred_packs)
        packs_str = ", ".join(packs_list[:4]) if packs_list else "general"

        lines = radar_banner_lines + [
            f"[Skills Vault Auto-Router] Detected context: {packs_str}.",
            "Read the top 1-2 most relevant SKILL.md files with read_file before acting:",
        ]
        total_len = sum(len(x) + 1 for x in lines)
        for item in filtered:
            tag = item["pack"] if item["pack"] else item["repo"]
            desc = re.sub(r"\s+", " ", (item["description"] or "")).strip()[:100]
            candidate = f"- `{item['slug']}` [{tag}]: {desc} -> `{item['abs_path']}`"
            if total_len + len(candidate) + 1 > 1450 and len(lines) > 2:
                break
            lines.append(candidate)
            total_len += len(candidate) + 1

        msg = "\n".join(lines)

        out = {
            "injectSteps": [
                {
                    "systemMessage": {
                        "systemMessage": msg,
                    }
                }
            ],
            "terminationBehavior": "",
        }
        print(json.dumps(out, ensure_ascii=False))
        return 0
    except Exception:  # noqa: BLE001
        _log_hook_error(traceback.format_exc())
        print("{}")
        return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="skillctl.py", description="Skills Vault CLI & Auto-Router")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats", help="Show vault & catalog statistics")

    p_search = sub.add_parser("search", help="Semantic FTS5 search across all skills")
    p_search.add_argument("query", help="Search query (English or Vietnamese)")
    p_search.add_argument("--pack", help="Filter by curated pack name")
    p_search.add_argument("--curated-only", action="store_true", help="Restrict to curated S+ skills")
    p_search.add_argument("--limit", type=int, default=8, help="Max results")
    p_search.add_argument("--json", action="store_true", help="Output JSON")

    p_show = sub.add_parser("show", help="Show full SKILL.md content for a skill")
    p_show.add_argument("name", help="Skill slug or query")

    p_route = sub.add_parser("route", help="Antigravity PreInvocation auto-router")
    p_route.add_argument("--hook", action="store_true", help="Read hook JSON from stdin")

    sub.add_parser("sync", help="Pull latest updates for all repos and rebuild catalog/plugin")

    p_scan = sub.add_parser("scan", help="Scan a file/skill/repo for malware and prompt injections")
    p_scan.add_argument("path", help="Target directory or file")
    p_scan.add_argument("--json", action="store_true", help="Output JSON")

    p_radar = sub.add_parser("radar", help="Run GitHub skill discovery and security freshness check")
    p_radar.add_argument("--discover", action="store_true", help="Query GitHub API for trending new repos")
    p_radar.add_argument("--scan-gateway", action="store_true", help="Scan core gateway skills")
    p_radar.add_argument("--trends", action="store_true", help="Fetch daily HF Papers, arXiv, OpenAlex, HN & CISA KEV trends")
    p_radar.add_argument("--all", action="store_true", help="Run scan-gateway + GitHub discover + daily trends")
    p_radar.add_argument("--background-refresh", action="store_true", help="Single-instance background refresh")
    p_radar.add_argument("--json", action="store_true", help="Output JSON")

    return parser


def cmd_sync(_args: argparse.Namespace) -> int:
    sync_script = VAULT_ROOT / "scripts" / "update_vault.sh"
    res = subprocess.run(["bash", str(sync_script)], check=False)
    return int(res.returncode)


def _run_radar_subcommand(argv: list[str]) -> int:
    res = subprocess.run([sys.executable, str(RADAR_SCRIPT_PATH), *argv], check=False)
    return int(res.returncode)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.cmd == "stats":
        return cmd_stats(args)
    if args.cmd == "search":
        return cmd_search(args)
    if args.cmd == "show":
        return cmd_show(args)
    if args.cmd == "route":
        return cmd_route(args)
    if args.cmd == "sync":
        return cmd_sync(args)
    if args.cmd == "scan":
        cmd = ["scan", args.path] + (["--json"] if args.json else [])
        return _run_radar_subcommand(cmd)
    if args.cmd == "radar":
        cmd = ["radar"]
        if args.discover:
            cmd.append("--discover")
        if args.scan_gateway:
            cmd.append("--scan-gateway")
        if args.trends:
            cmd.append("--trends")
        if args.all:
            cmd.append("--all")
        if args.background_refresh:
            cmd.append("--background-refresh")
        if args.json:
            cmd.append("--json")
        return _run_radar_subcommand(cmd)
    return 1


if __name__ == "__main__":
    sys.exit(main())
