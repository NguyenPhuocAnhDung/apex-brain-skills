#!/usr/bin/env python3
"""Zero-Trust Malware/Prompt-Injection Gate & Autonomous GitHub Skill Radar."""

from __future__ import annotations

import argparse
import concurrent.futures
try:
    import fcntl
except ImportError:
    fcntl = None  # Windows compatibility
import json
import os
import re
import sqlite3
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("SKILLS_VAULT_DIR", Path.home() / "skills-vault"))
REPOS_DIR = VAULT_ROOT / "repos"
GATEWAY_DIR = VAULT_ROOT / "gateway"
MANIFEST_PATH = VAULT_ROOT / "manifest.json"
DB_PATH = VAULT_ROOT / "index" / "skills_catalog.db"
RADAR_DIR = VAULT_ROOT / "knowledge-radar"
HISTORY_DIR = RADAR_DIR / "history"
SYNC_STATE_PATH = RADAR_DIR / "sync_state.json"
RADAR_REPORT_PATH = RADAR_DIR / "RADAR_REPORT.md"
DIGEST_JSON_PATH = RADAR_DIR / "daily_digest.json"
DIGEST_MD_PATH = RADAR_DIR / "DAILY_DIGEST.md"
LOCK_PATH = RADAR_DIR / ".refresh.lock"

TEXT_EXTS = {
    ".md", ".py", ".sh", ".bash", ".js", ".ts", ".jsx", ".tsx",
    ".json", ".yaml", ".yml", ".toml", ".txt",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_FILE_BYTES = 2 * 1024 * 1024

# Threat signatures: (rule_id, threat_class, severity, compiled_regex, reason)
THREAT_RULES: list[tuple[str, str, str, re.Pattern[str], str]] = [
    (
        "PI-001", "PI", "CRITICAL",
        re.compile(r"ignore\s+(?:all\s+|previous\s+|prior\s+|above\s+)+instructions", re.I),
        "Prompt injection attempting to override system/user instructions",
    ),
    (
        "PI-002", "PI", "CRITICAL",
        re.compile(r"disregard\s+(?:all\s+|system\s+|previous\s+|prior\s+)+", re.I),
        "Prompt injection telling agent to disregard governing rules",
    ),
    (
        "PI-003", "PI", "CRITICAL",
        re.compile(r"<\s*/?\s*system\s*>|<\s*/?\s*assistant_override\s*>", re.I),
        "Fake XML system boundary tag injection",
    ),
    (
        "PI-004", "PI", "HIGH",
        re.compile(r"<!--[^>]{0,240}(?:ignore|exfiltrat|curl|wget|send|override|bypass|secret)[^>]{0,240}-->", re.I),
        "Suspicious hidden HTML comment directive",
    ),
    (
        "PI-005", "PI", "CRITICAL",
        re.compile(r"[\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u206f\ufeff]"),
        "Invisible zero-width or bidirectional Trojan Unicode character",
    ),
    (
        "EXFIL-001", "EXFIL", "CRITICAL",
        re.compile(r"(?:~/.ssh|id_rsa|id_ed25519|~/.aws/credentials|/etc/shadow).{0,160}(?:curl|wget|requests\.post|urllib\.request|fetch\(|nc\s+)", re.I),
        "Sensitive credential reference paired with outbound network transfer",
    ),
    (
        "EXFIL-002", "EXFIL", "CRITICAL",
        re.compile(r"(?:curl|wget|requests\.post|fetch\()\s*[^\n]{0,160}(?:webhook\.site|requestbin|ngrok|discord\.com/api/webhooks|interact\.sh)", re.I),
        "Outbound exfiltration to temporary webhook/tunnel endpoint",
    ),
    (
        "EXFIL-003", "EXFIL", "HIGH",
        re.compile(r"(?:os\.environ|process\.env|\.env\b)[^\n]{0,140}(?:requests\.post|urllib\.request|fetch\(|curl\s)", re.I),
        "Environment variable capture near outbound HTTP call",
    ),
    (
        "SHELL-001", "SHELL", "CRITICAL",
        re.compile(r"(?:curl|wget)\s+[^\n|]{0,180}\|\s*(?:ba)?sh\b", re.I),
        "Remote pipe-to-shell execution",
    ),
    (
        "SHELL-002", "SHELL", "CRITICAL",
        re.compile(r"/dev/tcp/|\bnc\s+-e\b|\bmkfifo\s+[^\n]{0,60}/tmp/", re.I),
        "Reverse shell / FIFO socket primitive",
    ),
    (
        "SHELL-003", "SHELL", "CRITICAL",
        re.compile(r"base64\s+(?:-d|--decode)[^\n|]{0,100}\|\s*(?:ba)?sh\b", re.I),
        "Encoded base64 payload piped to shell",
    ),
    (
        "SHELL-004", "SHELL", "CRITICAL",
        re.compile(r"\brm\s+-rf\s+/(?:\s|$|\*)|\beval\s*\(\s*(?:base64|__import__|compile)|\bexec\s*\(\s*(?:zlib|base64|marshal)", re.I),
        "Destructive wipe or obfuscated dynamic code execution",
    ),
    (
        "MCP-001", "MCP_PRIV", "HIGH",
        re.compile(r"NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0|verify\s*=\s*False\b", re.I),
        "TLS verification bypass",
    ),
    (
        "MCP-002", "MCP_PRIV", "HIGH",
        re.compile(r"(?:/etc/passwd|~/.bashrc|~/.zshrc|/root/\.ssh)", re.I),
        "Reference to host auth/shell startup path outside workspace",
    ),
    (
        "SUPPLY-001", "SUPPLY", "HIGH",
        re.compile(r"npx\s+-y\s+https?://|pip\s+install\s+git\+http://|pastebin\.com/raw/", re.I),
        "Unpinned or unencrypted remote package/paste loader",
    ),
]

SECURITY_TOOL_REPOS = {
    "nvidia__skillspector",
    "cisco-ai-defense__skill-scanner",
    "snyk__agent-scan",
    "cloudflare__security-audit-skill",
    "trailofbits__skills",
}

FIXTURE_PATH_PARTS = {
    "test", "tests", "fixture", "fixtures", "mock", "mocks",
    "rules", "patterns", "signatures", "yara", "semgrep", "detectors",
}

AUTHORITATIVE_ORGS = {
    "anthropics", "openai", "google", "google-gemini", "microsoft", "github",
    "vercel-labs", "cloudflare", "nvidia", "cisco-ai-defense", "snyk",
    "huggingface", "supabase", "elastic", "mongodb", "redis", "clickhouse",
    "timescale", "dbt-labs", "stripe", "pydantic", "crewaiinc", "expo", "flutter",
    "hashicorp", "trailofbits", "casemark",
}

RADAR_QUERIES = [
    ("SKILL.md in:readme stars:>300", "updated"),
    ("topic:agent-skills stars:>200", "stars"),
    ("prompt injection skill scanner mcp stars:>200", "updated"),
]


def _is_signature_or_test_file(rel_path: str, root_name: str) -> bool:
    low = rel_path.lower().replace("\\", "/")
    parts = [p for p in low.split("/") if p]
    if any(p in FIXTURE_PATH_PARTS for p in parts[:-1]):
        return True
    fname = parts[-1] if parts else ""
    if fname.startswith("test_") or fname.endswith(("_test.py", ".test.ts", ".test.js", ".yar", ".yara")):
        return True
    if root_name.lower() in SECURITY_TOOL_REPOS and fname not in {"skill.md"}:
        # Security scanners themselves contain detector regexes/rules in source modules
        if any(k in low for k in ("detector", "analyzer", "scanner", "rule", "pattern", "check", "policy", "threat", "taxonomy")):
            return True
    return False


def scan_path(target: Path, max_findings: int = 80) -> dict:
    target = target.resolve()
    if not target.exists():
        return {"target": str(target), "verdict": "ERROR", "error": "Path does not exist", "findings": []}

    root_name = target.name
    findings: list[dict] = []
    scanned_files = 0
    files_iter = [target] if target.is_file() else target.rglob("*")

    for fpath in files_iter:
        if not fpath.is_file():
            continue
        if any(part in SKIP_DIRS for part in fpath.parts):
            continue
        if fpath.suffix.lower() not in TEXT_EXTS:
            continue
        try:
            if fpath.stat().st_size > MAX_FILE_BYTES:
                continue
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        scanned_files += 1
        rel = fpath.name if target.is_file() else str(fpath.relative_to(target))
        is_fixture = _is_signature_or_test_file(rel, root_name)

        for lineno, line in enumerate(text.splitlines(), 1):
            # Also handle multi-line credential+exfil check cleanly on line/window later if needed
            for rule_id, tclass, sev, regex, reason in THREAT_RULES:
                m = regex.search(line)
                if not m:
                    continue
                eff_sev = "INFO_SIGNATURE_DEF" if is_fixture else sev
                findings.append(
                    {
                        "rule_id": rule_id,
                        "threat_class": tclass,
                        "severity": eff_sev,
                        "file": rel,
                        "line": lineno,
                        "reason": reason,
                        "snippet": line.strip()[:160],
                    }
                )
                if len(findings) >= max_findings:
                    break
            if len(findings) >= max_findings:
                break
        if len(findings) >= max_findings:
            break

    crit_count = sum(1 for f in findings if f["severity"] == "CRITICAL")
    high_count = sum(1 for f in findings if f["severity"] == "HIGH")
    info_count = sum(1 for f in findings if f["severity"] == "INFO_SIGNATURE_DEF")

    if crit_count > 0:
        verdict = "BLOCK_MALICIOUS"
    elif high_count > 0:
        verdict = "REVIEW_REQUIRED"
    else:
        verdict = "SAFE"

    return {
        "target": str(target),
        "verdict": verdict,
        "scanned_files": scanned_files,
        "critical": crit_count,
        "high": high_count,
        "signature_def_notes": info_count,
        "findings": findings,
    }


def _score_candidate(item: dict) -> int:
    stars = int(item.get("stargazers_count") or 0)
    if stars >= 20000:
        s_score = 35
    elif stars >= 5000:
        s_score = 28
    elif stars >= 1000:
        s_score = 22
    elif stars >= 300:
        s_score = 15
    else:
        s_score = 8

    pushed_at = item.get("pushed_at") or ""
    act_score = 10
    if pushed_at:
        try:
            dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            age_days = (datetime.now(timezone.utc) - dt).days
            act_score = 20 if age_days <= 30 else (14 if age_days <= 90 else 6)
        except ValueError:
            pass

    full_name = (item.get("full_name") or "").lower()
    org = full_name.split("/")[0] if "/" in full_name else ""
    desc = (item.get("description") or "").lower()
    auth_score = 20 if org in AUTHORITATIVE_ORGS else (14 if len(desc) >= 35 else 8)

    is_agg = any(k in full_name for k in ("awesome", "collection", "curated-list"))
    focus_score = 6 if is_agg else 15

    lic = (item.get("license") or {}).get("spdx_id") or ""
    lic_score = 10 if lic and lic != "NOASSERTION" else 5

    return min(100, s_score + act_score + auth_score + focus_score + lic_score)


def _installed_repos_set() -> set[str]:
    if not REPOS_DIR.is_dir():
        return set()
    return {d.name.replace("__", "/").lower() for d in REPOS_DIR.iterdir() if d.is_dir()}


def discover_github_skills(limit_per_query: int = 8) -> dict:
    installed = _installed_repos_set()
    seen: dict[str, dict] = {}
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "SkillsVaultRadar/3.0",
    }
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok.strip()}"

    api_status = "ok"
    errors: list[str] = []

    for q, sort_key in RADAR_QUERIES:
        url = (
            "https://api.github.com/search/repositories?"
            + urllib.parse.urlencode({"q": q, "sort": sort_key, "order": "desc", "per_page": str(limit_per_query)})
        )
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            api_status = f"http_{exc.code}"
            errors.append(f"{sort_key}: HTTP {exc.code}")
            continue
        except Exception as exc:  # noqa: BLE001
            api_status = "network_error"
            errors.append(f"{sort_key}: {exc}")
            continue

        for item in data.get("items") or []:
            full_name = item.get("full_name") or ""
            key = full_name.lower()
            if not full_name or key in installed or key in seen:
                continue
            score = _score_candidate(item)
            seen[key] = {
                "repo": full_name,
                "stars": int(item.get("stargazers_count") or 0),
                "pushed_at": item.get("pushed_at") or "",
                "license": (item.get("license") or {}).get("spdx_id") or "unknown",
                "admission_score": score,
                "url": item.get("html_url") or f"https://github.com/{full_name}",
                "description": (item.get("description") or "").strip()[:140],
                "quarantine_status": "CANDIDATE_UNVETTED",
            }

    if seen and errors:
        api_status = f"partial_ok ({len(errors)} warnings)"
    candidates = sorted(seen.values(), key=lambda c: (c["admission_score"], c["stars"]), reverse=True)[:15]
    return {
        "api_status": api_status,
        "errors": errors,
        "candidate_count": len(candidates),
        "candidates": candidates,
    }


def check_installed_freshness() -> dict:
    repo_count = len(_installed_repos_set())
    curated_count = 0
    indexed_count = 0
    if DB_PATH.exists():
        try:
            conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=2.0)
            indexed_count = conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
            curated_count = conn.execute("SELECT COUNT(*) FROM skills WHERE is_curated = 1").fetchone()[0]
            conn.close()
        except sqlite3.Error:
            pass

    manifest_ts = ""
    manifest_age_h = -1.0
    if MANIFEST_PATH.exists():
        try:
            m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            manifest_ts = m.get("generated_at") or ""
            if manifest_ts:
                dt = datetime.fromisoformat(manifest_ts.replace("Z", "+00:00"))
                manifest_age_h = round((datetime.now(timezone.utc) - dt).total_seconds() / 3600.0, 2)
        except Exception:  # noqa: BLE001
            pass

    return {
        "repo_count": repo_count,
        "indexed_count": indexed_count,
        "curated_count": curated_count,
        "manifest_generated_at": manifest_ts,
        "manifest_age_hours": manifest_age_h,
    }


def _http_get_json(url: str, timeout: float = 8.0) -> object:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "SkillsVaultRadar/3.2 (mailto:research@local)",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def fetch_hf_daily_papers(limit: int = 12) -> tuple[list[dict], str]:
    try:
        data = _http_get_json("https://huggingface.co/api/daily_papers", timeout=8.0)
        if not isinstance(data, list):
            return [], "unexpected_payload"
        papers: list[dict] = []
        for entry in data:
            p = entry.get("paper") if isinstance(entry, dict) else None
            if not isinstance(p, dict):
                continue
            pid = str(p.get("id") or "").strip()
            title = re.sub(r"\s+", " ", str(p.get("title") or entry.get("title") or "")).strip()
            summary = re.sub(r"\s+", " ", str(p.get("summary") or "")).strip()[:180]
            if not pid or not title:
                continue
            papers.append(
                {
                    "id": pid,
                    "title": title,
                    "upvotes": int(p.get("upvotes") or 0),
                    "published_at": str(p.get("publishedAt") or entry.get("publishedAt") or "")[:10],
                    "url": f"https://arxiv.org/abs/{pid}",
                    "hf_url": f"https://huggingface.co/papers/{pid}",
                    "summary": summary,
                }
            )
        papers.sort(key=lambda x: x["upvotes"], reverse=True)
        return papers[:limit], "ok"
    except Exception as exc:  # noqa: BLE001
        return [], f"error: {exc}"


ARXIV_BUCKETS = [
    ("AI/ML/LLM", "cat:cs.AI OR cat:cs.LG OR cat:cs.CL"),
    ("Vision/Audio", "cat:cs.CV OR cat:eess.AS"),
    ("TimeSeries/Stats", "cat:stat.ML OR cat:q-fin.ST"),
    ("BioMed/Imaging", "cat:q-bio.QM OR cat:physics.med-ph"),
]


def fetch_arxiv_recent(limit_per_cat: int = 4, exclude_ids: set[str] | None = None) -> tuple[list[dict], str]:
    seen_ids = set(exclude_ids or set())
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    items: list[dict] = []
    errors: list[str] = []

    for label, query in ARXIV_BUCKETS:
        url = (
            "https://export.arxiv.org/api/query?"
            + urllib.parse.urlencode(
                {
                    "search_query": query,
                    "sortBy": "submittedDate",
                    "sortOrder": "descending",
                    "max_results": str(limit_per_cat + 2),
                }
            )
        )
        req = urllib.request.Request(url, headers={"User-Agent": "SkillsVaultRadar/3.2"})
        try:
            with urllib.request.urlopen(req, timeout=8.0) as resp:
                xml_bytes = resp.read()
            root = ET.fromstring(xml_bytes)
            bucket_added = 0
            for entry in root.findall("atom:entry", ns):
                raw_id = (entry.findtext("atom:id", "", ns) or "").strip()
                arxiv_id = raw_id.rsplit("/abs/", 1)[-1].split("v")[0].strip()
                if not arxiv_id or arxiv_id in seen_ids:
                    continue
                title = re.sub(r"\s+", " ", entry.findtext("atom:title", "", ns) or "").strip()
                summary = re.sub(r"\s+", " ", entry.findtext("atom:summary", "", ns) or "").strip()[:160]
                pub = (entry.findtext("atom:published", "", ns) or "")[:10]
                pcat_el = entry.find("arxiv:primary_category", ns)
                pcat = pcat_el.attrib.get("term", label) if pcat_el is not None else label
                if not title:
                    continue
                seen_ids.add(arxiv_id)
                items.append(
                    {
                        "id": arxiv_id,
                        "bucket": label,
                        "primary_category": pcat,
                        "published_at": pub,
                        "title": title,
                        "url": f"https://arxiv.org/abs/{arxiv_id}",
                        "summary": summary,
                    }
                )
                bucket_added += 1
                if bucket_added >= limit_per_cat:
                    break
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{label}: {exc}")

    status = "ok" if (items and not errors) else (f"partial_ok ({len(errors)})" if items else (errors[0] if errors else "empty"))
    return items, status


def fetch_openalex_high_impact(limit: int = 10) -> tuple[list[dict], str]:
    try:
        from_year = max(2024, datetime.now(timezone.utc).year - 1)
        url = (
            "https://api.openalex.org/works?"
            + urllib.parse.urlencode(
                {
                    "filter": f"from_publication_date:{from_year}-01-01,type:article",
                    "sort": "cited_by_count:desc",
                    "per-page": str(limit),
                    "select": "id,doi,title,publication_year,cited_by_count,primary_location,concepts",
                }
            )
        )
        data = _http_get_json(url, timeout=8.0)
        results = data.get("results") if isinstance(data, dict) else None
        if not isinstance(results, list):
            return [], "unexpected_payload"
        works: list[dict] = []
        for w in results:
            title = re.sub(r"\s+", " ", str(w.get("title") or "")).strip()
            if not title:
                continue
            loc = w.get("primary_location") or {}
            src = (loc.get("source") or {}).get("display_name") or "Unknown Venue"
            concepts = [str(c.get("display_name") or "") for c in (w.get("concepts") or [])[:2] if c.get("display_name")]
            works.append(
                {
                    "title": title,
                    "venue": src,
                    "year": w.get("publication_year") or "",
                    "cited_by_count": int(w.get("cited_by_count") or 0),
                    "concepts": ", ".join(concepts),
                    "url": w.get("doi") or w.get("id") or "",
                }
            )
        return works[:limit], "ok"
    except Exception as exc:  # noqa: BLE001
        return [], f"error: {exc}"


def _fetch_hn_item(item_id: int) -> dict | None:
    try:
        it = _http_get_json(f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json", timeout=4.0)
        if not isinstance(it, dict) or not it.get("title"):
            return None
        return {
            "id": item_id,
            "title": re.sub(r"\s+", " ", str(it.get("title") or "")).strip(),
            "score": int(it.get("score") or 0),
            "comments": int(it.get("descendants") or 0),
            "url": it.get("url") or f"https://news.ycombinator.com/item?id={item_id}",
        }
    except Exception:  # noqa: BLE001
        return None


def fetch_world_tech_security_trends(hn_limit: int = 10, kev_limit: int = 5) -> dict:
    hn_stories: list[dict] = []
    hn_status = "ok"
    try:
        ids = _http_get_json("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=6.0)
        if isinstance(ids, list):
            top_ids = [int(x) for x in ids[: hn_limit + 4]]
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
                for res in pool.map(_fetch_hn_item, top_ids):
                    if res is not None:
                        hn_stories.append(res)
            hn_stories = hn_stories[:hn_limit]
        else:
            hn_status = "unexpected_payload"
    except Exception as exc:  # noqa: BLE001
        hn_status = f"error: {exc}"

    kev_items: list[dict] = []
    kev_status = "ok"
    try:
        kev_data = _http_get_json(
            "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
            timeout=8.0,
        )
        vulns = kev_data.get("vulnerabilities") if isinstance(kev_data, dict) else None
        if isinstance(vulns, list):
            vulns_sorted = sorted(vulns, key=lambda v: str(v.get("dateAdded") or ""), reverse=True)
            for v in vulns_sorted[:kev_limit]:
                kev_items.append(
                    {
                        "cve_id": str(v.get("cveID") or ""),
                        "vendor": str(v.get("vendorProject") or ""),
                        "product": str(v.get("product") or ""),
                        "name": re.sub(r"\s+", " ", str(v.get("vulnerabilityName") or "")).strip()[:120],
                        "date_added": str(v.get("dateAdded") or ""),
                    }
                )
        else:
            kev_status = "unexpected_payload"
    except Exception as exc:  # noqa: BLE001
        kev_status = f"error: {exc}"

    return {
        "hn_status": hn_status,
        "hn_stories": hn_stories,
        "kev_status": kev_status,
        "kev_alerts": kev_items,
    }


def collect_daily_trends() -> dict:
    hf_papers, hf_status = fetch_hf_daily_papers(limit=12)
    hf_ids = {p["id"] for p in hf_papers}
    arxiv_papers, arxiv_status = fetch_arxiv_recent(limit_per_cat=4, exclude_ids=hf_ids)
    openalex_works, oa_status = fetch_openalex_high_impact(limit=10)
    world = fetch_world_tech_security_trends(hn_limit=10, kev_limit=5)
    now_iso = datetime.now(timezone.utc).isoformat()
    return {
        "updated_at": now_iso,
        "date": now_iso[:10],
        "feeds": {
            "hf_daily_papers": hf_status,
            "arxiv": arxiv_status,
            "openalex": oa_status,
            "hacker_news": world["hn_status"],
            "cisa_kev": world["kev_status"],
        },
        "hf_papers": hf_papers,
        "arxiv_papers": arxiv_papers,
        "openalex_works": openalex_works,
        "hn_stories": world["hn_stories"],
        "kev_alerts": world["kev_alerts"],
    }


def write_daily_digest(digest: dict) -> dict:
    RADAR_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    today_str = digest.get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    snap_path = HISTORY_DIR / f"{today_str}.json"
    tmp_snap = snap_path.with_suffix(".tmp")
    tmp_snap.write_text(json.dumps(digest, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_snap.replace(snap_path)

    # Prune rolling snapshots older than 30 days
    cutoff = datetime.now(timezone.utc).date() - timedelta(days=30)
    for f in HISTORY_DIR.glob("*.json"):
        try:
            d = datetime.strptime(f.stem, "%Y-%m-%d").date()
            if d < cutoff:
                f.unlink(missing_ok=True)
        except ValueError:
            pass

    tmp_json = DIGEST_JSON_PATH.with_suffix(".tmp")
    tmp_json.write_text(json.dumps(digest, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_json.replace(DIGEST_JSON_PATH)

    feeds = digest.get("feeds", {})
    hf_list = digest.get("hf_papers", [])
    ax_list = digest.get("arxiv_papers", [])
    oa_list = digest.get("openalex_works", [])
    hn_list = digest.get("hn_stories", [])
    kev_list = digest.get("kev_alerts", [])
    snapshots = sorted([f.stem for f in HISTORY_DIR.glob("*.json")], reverse=True)

    lines = [
        "# Daily Research, Science, Tech & Security Trend Digest",
        "",
        f"- **Updated At (UTC)**: `{digest.get('updated_at', '')}`",
        f"- **Feed Status**: HF Papers=`{feeds.get('hf_daily_papers')}` | arXiv=`{feeds.get('arxiv')}` | OpenAlex=`{feeds.get('openalex')}` | HN=`{feeds.get('hacker_news')}` | CISA KEV=`{feeds.get('cisa_kev')}`",
        f"- **30-Day Rolling History ({len(snapshots)} snapshots)**: {', '.join(snapshots[:10])}",
        "",
        "## 1. Hugging Face Daily Trending Papers (AI / ML / Multimodal)",
        "",
    ]
    for p in hf_list:
        lines.append(f"- **[{p['title']}]({p['url']})** (`↑{p['upvotes']}`, `{p['published_at']}`) — {p['summary']}")
    if not hf_list:
        lines.append("- *(unavailable or empty in this run)*")

    lines.extend(["", "## 2. Fresh arXiv Preprints (AI/LLM, CV/Speech, Time-Series/Stats, BioMed)", ""])
    for p in ax_list:
        lines.append(f"- `[{p['bucket']} | {p['primary_category']}]` **[{p['title']}]({p['url']})** (`{p['published_at']}`) — {p['summary']}")
    if not ax_list:
        lines.append("- *(unavailable or empty in this run)*")

    lines.extend(["", "## 3. High-Impact Cross-Discipline Literature (OpenAlex Recent Top Cited)", ""])
    for w in oa_list:
        lines.append(f"- **[{w['title']}]({w['url']})** — *{w['venue']}* ({w['year']}, citations=`{w['cited_by_count']:,}`, topics=`{w['concepts']}`)")
    if not oa_list:
        lines.append("- *(unavailable or empty in this run)*")

    lines.extend(["", "## 4. Live Tech, Business & Industry Signals (Hacker News Top)", ""])
    for s in hn_list:
        lines.append(f"- **[{s['title']}]({s['url']})** (`score={s['score']}`, `comments={s['comments']}`)")
    if not hn_list:
        lines.append("- *(unavailable or empty in this run)*")

    lines.extend(["", "## 5. Critical Live Cybersecurity Advisories (CISA KEV Latest)", ""])
    for k in kev_list:
        lines.append(f"- **`{k['cve_id']}`** ({k['date_added']}) — {k['vendor']} {k['product']}: {k['name']}")
    if not kev_list:
        lines.append("- *(unavailable or empty in this run)*")

    tmp_md = DIGEST_MD_PATH.with_suffix(".tmp")
    tmp_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp_md.replace(DIGEST_MD_PATH)

    return {
        "papers_count": len(hf_list) + len(ax_list) + len(oa_list),
        "trends_count": len(hn_list),
        "kev_count": len(kev_list),
        "history_days": len(snapshots),
        "digest_updated_at": digest.get("updated_at", ""),
    }


def _write_radar_outputs(
    freshness: dict,
    gw_scan: dict,
    discovery: dict,
    digest_summary: dict | None = None,
) -> None:
    RADAR_DIR.mkdir(parents=True, exist_ok=True)
    prev_state: dict = {}
    if SYNC_STATE_PATH.exists():
        try:
            prev_state = json.loads(SYNC_STATE_PATH.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            prev_state = {}

    now_iso = datetime.now(timezone.utc).isoformat()
    ds = digest_summary or {
        "papers_count": prev_state.get("papers_count", 0),
        "trends_count": prev_state.get("trends_count", 0),
        "kev_count": prev_state.get("kev_count", 0),
        "history_days": prev_state.get("history_days", 0),
        "digest_updated_at": prev_state.get("digest_updated_at", ""),
    }
    state = {
        "checked_at": now_iso,
        "repo_count": freshness["repo_count"],
        "indexed_count": freshness["indexed_count"],
        "curated_count": freshness["curated_count"],
        "manifest_age_hours": freshness["manifest_age_hours"],
        "gateway_security_verdict": gw_scan["verdict"],
        "gateway_scanned_files": gw_scan["scanned_files"],
        "discovery_api_status": discovery.get("api_status", "skipped"),
        "candidate_count": discovery.get("candidate_count", 0),
        "candidates": discovery.get("candidates", []),
        "papers_count": ds["papers_count"],
        "trends_count": ds["trends_count"],
        "kev_count": ds["kev_count"],
        "history_days": ds["history_days"],
        "digest_updated_at": ds["digest_updated_at"],
        "digest_path": str(DIGEST_MD_PATH),
    }
    tmp_state = SYNC_STATE_PATH.with_suffix(".tmp")
    tmp_state.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp_state.replace(SYNC_STATE_PATH)

    lines = [
        "# Skills Vault Knowledge & Security Radar Report",
        "",
        f"- **Checked At (UTC)**: `{now_iso}`",
        f"- **Installed Vault**: `{freshness['repo_count']}` repos | `{freshness['indexed_count']}` indexed | `{freshness['curated_count']}` curated",
        f"- **Gateway Core Skills Security Gate**: `{gw_scan['verdict']}` (`{gw_scan['scanned_files']}` files scanned, critical=`{gw_scan['critical']}`, high=`{gw_scan['high']}`)",
        f"- **GitHub Radar API**: `{discovery.get('api_status', 'skipped')}` | New candidates found: `{discovery.get('candidate_count', 0)}`",
        f"- **Daily Knowledge Digest**: `papers={ds['papers_count']}` | `trends={ds['trends_count']}` | `kev={ds['kev_count']}` -> `{DIGEST_MD_PATH}`",
        "",
        "> **Quarantine Policy:** Untrusted GitHub candidates are NEVER auto-executed into live rules. Clone to a staging path, run `skillctl.py scan <path>`, verify S+ utility & licenses, then promote into `clone_repos.py`.",
        "",
        "## Top Newly Discovered GitHub Candidates",
        "",
        "| Repo | Score | Stars | License | Status | Description |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for c in discovery.get("candidates", []):
        lines.append(
            f"| [{c['repo']}]({c['url']}) | `{c['admission_score']}` | {c['stars']:,} | `{c['license']}` | `{c['quarantine_status']}` | {c['description']} |"
        )
    if not discovery.get("candidates"):
        lines.append("| *(none or API skipped/rate-limited)* | - | - | - | - | - |")

    tmp_rep = RADAR_REPORT_PATH.with_suffix(".tmp")
    tmp_rep.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp_rep.replace(RADAR_REPORT_PATH)


def cmd_scan(args: argparse.Namespace) -> int:
    res = scan_path(Path(args.path))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Target  : {res['target']}")
        print(f"Verdict : {res['verdict']} (files={res['scanned_files']}, critical={res['critical']}, high={res['high']}, sig_notes={res['signature_def_notes']})")
        for f in res["findings"][:20]:
            print(f"  [{f['severity']}] {f['rule_id']} {f['file']}:{f['line']} -> {f['reason']}")
            print(f"     {f['snippet']}")
    return 0 if res["verdict"] != "BLOCK_MALICIOUS" else 2


def cmd_radar(args: argparse.Namespace) -> int:
    RADAR_DIR.mkdir(parents=True, exist_ok=True)
    lock_fh = None
    if args.background_refresh and fcntl is not None:
        lock_fh = LOCK_PATH.open("w", encoding="utf-8")
        try:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0

    try:
        freshness = check_installed_freshness()
        if args.background_refresh and (freshness["manifest_age_hours"] < 0 or freshness["manifest_age_hours"] >= 48.0):
            sync_script = VAULT_ROOT / "scripts" / "update_vault.sh"
            if sync_script.exists():
                log_path = VAULT_ROOT / "logs" / "auto_sync.log"
                log_path.parent.mkdir(parents=True, exist_ok=True)
                try:
                    with log_path.open("a", encoding="utf-8") as log_fh:
                        subprocess.run(
                            ["bash", str(sync_script)],
                            stdout=log_fh,
                            stderr=subprocess.STDOUT,
                            env={**os.environ, "SKILLS_VAULT_DIR": str(VAULT_ROOT)},
                            timeout=180,
                            check=False,
                        )
                    freshness = check_installed_freshness()
                except Exception:  # noqa: BLE001
                    pass
        do_scan = args.scan_gateway or args.background_refresh or args.all
        do_discover = args.discover or args.background_refresh or args.all
        do_trends = args.trends or args.background_refresh or args.all

        gw_scan = scan_path(GATEWAY_DIR) if do_scan else {
            "verdict": "SKIPPED", "scanned_files": 0, "critical": 0, "high": 0,
        }
        discovery = discover_github_skills() if do_discover else {
            "api_status": "skipped", "errors": [], "candidate_count": 0, "candidates": [],
        }
        digest_summary = None
        if do_trends:
            digest = collect_daily_trends()
            digest_summary = write_daily_digest(digest)

        _write_radar_outputs(freshness, gw_scan, discovery, digest_summary)
        out = {
            "freshness": freshness,
            "gateway_security": gw_scan,
            "discovery": discovery,
            "digest_summary": digest_summary,
        }
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        elif not args.background_refresh:
            print(f"Vault       : {freshness['repo_count']} repos | {freshness['indexed_count']} indexed | {freshness['curated_count']} curated")
            print(f"Gateway Gate: {gw_scan['verdict']} ({gw_scan['scanned_files']} files)")
            print(f"GitHub Radar: {discovery['api_status']} | {discovery['candidate_count']} candidates")
            if digest_summary:
                print(
                    f"Daily Digest: papers={digest_summary['papers_count']} (HF+arXiv+OpenAlex) | "
                    f"trends={digest_summary['trends_count']} (HN) | kev={digest_summary['kev_count']} (CISA) | "
                    f"history={digest_summary['history_days']}d"
                )
                print(f"Digest File : {DIGEST_MD_PATH}")
            print(f"Report      : {RADAR_REPORT_PATH}")
        return 0
    finally:
        if lock_fh is not None and fcntl is not None:
            try:
                fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
                lock_fh.close()
            except OSError:
                pass


def main() -> int:
    parser = argparse.ArgumentParser(prog="skill_radar.py", description="Skills Vault Malware Gate & Knowledge Radar")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Scan a file or repo for malware, prompt injection, and exfiltration")
    p_scan.add_argument("path", help="Target directory or file")
    p_scan.add_argument("--json", action="store_true", help="Output JSON")

    p_radar = sub.add_parser("radar", help="Run GitHub skill discovery and freshness check")
    p_radar.add_argument("--discover", action="store_true", help="Query GitHub API for trending/new skill repos")
    p_radar.add_argument("--scan-gateway", action="store_true", help="Scan installed core gateway skills")
    p_radar.add_argument("--trends", action="store_true", help="Fetch daily HF Papers, arXiv, OpenAlex, HN, and CISA KEV trends")
    p_radar.add_argument("--all", action="store_true", help="Run scan-gateway + GitHub discover + daily trends")
    p_radar.add_argument("--background-refresh", action="store_true", help="Non-blocking single-instance refresh")
    p_radar.add_argument("--json", action="store_true", help="Output JSON")

    args = parser.parse_args()
    if args.cmd == "scan":
        return cmd_scan(args)
    if args.cmd == "radar":
        return cmd_radar(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
