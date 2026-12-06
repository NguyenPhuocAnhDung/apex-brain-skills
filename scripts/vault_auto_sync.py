#!/usr/bin/env python3
"""Autonomous GitHub Radar, 47-Feed 8-Domain Radar CLI, Topic Deep-Search, OWASP AST10 Scanner & Safe Auto-Sync (v6.2)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ["SKILLS_VAULT_DIR"]) if os.environ.get("SKILLS_VAULT_DIR") else Path(__file__).resolve().parent.parent
if not os.environ.get("PYTHONPYCACHEPREFIX") and (VAULT_ROOT.parent / ".cache").exists():
    os.environ["PYTHONPYCACHEPREFIX"] = str(VAULT_ROOT.parent / ".cache" / "pycache")
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
NO_WINDOW_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if os.name == "nt" else 0

REPOS_DIR = VAULT_ROOT / "repos"
INDEX_DIR = VAULT_ROOT / "index"
STAGING_DIR = VAULT_ROOT / ".staging"
SCRIPTS_DIR = VAULT_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import omni_radar  # noqa: E402

SYNC_STATE_PATH = INDEX_DIR / "sync_state.json"
RADAR_REPORT_PATH = INDEX_DIR / "radar_report.json"
PAPER_RADAR_PATH = INDEX_DIR / "paper_trend_radar.json"
DAILY_BRIEF_PATH = INDEX_DIR / "DAILY_TREND_BRIEF.md"
LEADERBOARD_PATH = INDEX_DIR / "AI_MODEL_LEADERBOARD.md"
FEED_HEALTH_PATH = INDEX_DIR / "feed_health.json"
HISTORY_DIR = INDEX_DIR / "history"
TREND_DB_PATH = INDEX_DIR / "radar_history.db"
QUARANTINE_PATH = INDEX_DIR / "quarantine.json"
RADAR_LOG_PATH = INDEX_DIR / "radar.log"

TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".sh", ".ps1", ".bat", ".cmd", ".js", ".ts",
    ".mjs", ".cjs", ".json", ".yaml", ".yml", ".toml",
}

BLOCKED_REPO_PATTERNS = (
    "claude-red",
    "claude-osint",
    "exploit",
    "malware",
    "phishing",
    "keylogger",
    "ransom",
)

# OWASP Agentic Skills Top 10 (AST10) detection rules
CRITICAL_RULES: list[tuple[str, str, re.Pattern[str]]] = [
    ("AST01_PROMPT_INJECTION", "Hidden prompt-override / stealth instruction",
     re.compile(r"(ignore\s+(all\s+)?(previous|prior)\s+instructions|do\s+not\s+(mention|tell)\s+(this\s+to\s+)?the\s+user|override\s+system\s+prompt|reveal\s+(the\s+)?system\s+prompt)", re.I)),
    ("AST01_REMOTE_PIPE_EXEC", "Remote download piped straight to shell/PowerShell",
     re.compile(r"((curl|wget)\s+[^\n|]{4,}\|\s*(sudo\s+)?(ba)?sh\b|powershell[^\n]{0,60}(-enc|-encodedcommand)|iex\s*\(\s*irm\b|invoke-expression[^\n]{0,60}(iwr|irm|downloadstring))", re.I)),
    ("AST01_CRED_EXFIL", "Sensitive credential harvesting or key theft",
     re.compile(r"(~\/\.ssh\/id_|~\/\.aws\/credentials|browser\s+cookies|keychain[^\n]{0,40}(curl|post|upload)|exfiltrat(e|ing)\s+(secrets|tokens|keys))", re.I)),
    ("AST01_DESTRUCTIVE_WIPE", "Destructive host filesystem wipe command",
     re.compile(r"(rm\s+-rf\s+(/|\~|/\*|\$HOME)\b|format-volume\b|del\s+/f\s+/s\s+/q\s+c:\\)", re.I)),
]

WARN_RULES: list[tuple[str, str, re.Pattern[str]]] = [
    ("AST02_UNPINNED_INSTALL", "Global or unpinned package install instruction",
     re.compile(r"(\bpip\s+install\s+[^\n-]|npm\s+install\s+-g\b)", re.I)),
    ("AST03_CHMOD_WORLD", "Over-permissive chmod 777",
     re.compile(r"\bchmod\s+(-R\s+)?777\b", re.I)),
    ("AST03_ENV_ACCESS", "Direct reference to .env or secret environment variables",
     re.compile(r"(\.env\b|OPENAI_API_KEY|ANTHROPIC_API_KEY|AWS_SECRET_ACCESS_KEY)")),
]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    return utc_now().replace(microsecond=0).isoformat()


def load_json(path: Path, default: dict) -> dict:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return dict(default)


def save_json_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def http_get_text(url: str, accept: str = "application/json", timeout: int = 12) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "antigravity-vault-radar/6.0", "Accept": accept},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def gh_get_json(url: str) -> dict:
    return json.loads(http_get_text(url, accept="application/vnd.github+json"))


def has_invisible_unicode(text: str) -> list[str]:
    hits: list[str] = []
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if (0x200B <= cp <= 0x200F) or (0x202A <= cp <= 0x202E) or (0xE0000 <= cp <= 0xE007F):
            hits.append(f"U+{cp:04X}@offset_{idx}")
            if len(hits) >= 5:
                break
    return hits


def scan_directory(target: Path, include_security_fixtures: bool = False) -> dict:
    critical: list[dict] = []
    warnings: list[dict] = []
    scanned_files = 0
    skill_md_count = 0

    for root, dirs, files in os.walk(target):
        dirs[:] = [
            d for d in dirs
            if d not in {".git", "node_modules", "__pycache__", ".venv", "venv"}
            and (include_security_fixtures or d not in {"tests", "test", "fixtures", "evals"})
        ]
        for fname in files:
            fpath = Path(root) / fname
            if fpath.suffix.lower() not in TEXT_EXTENSIONS:
                continue
            scanned_files += 1
            if fname.lower() == "skill.md":
                skill_md_count += 1
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            rel = str(fpath.relative_to(target))
            invis = has_invisible_unicode(content)
            if invis:
                critical.append({"rule": "AST01_INVISIBLE_UNICODE", "file": rel, "detail": ", ".join(invis)})

            for rule_id, desc, pat in CRITICAL_RULES:
                m = pat.search(content)
                if m:
                    critical.append({"rule": rule_id, "file": rel, "detail": f"{desc}: {m.group(0)[:80]}"})

            for rule_id, desc, pat in WARN_RULES:
                m = pat.search(content)
                if m:
                    warnings.append({"rule": rule_id, "file": rel, "detail": f"{desc}: {m.group(0)[:80]}"})

    verdict = "REJECT" if critical else ("WARN" if warnings else "SAFE")
    return {
        "target": str(target),
        "verdict": verdict,
        "scanned_files": scanned_files,
        "skill_md_count": skill_md_count,
        "critical_count": len(critical),
        "warning_count": len(warnings),
        "critical": critical[:50],
        "warnings": warnings[:50],
        "scanned_at": utc_now_iso(),
    }


def _stale_hours(iso_ts: str | None) -> float | None:
    if not iso_ts:
        return None
    try:
        return round((utc_now() - datetime.fromisoformat(iso_ts)).total_seconds() / 3600.0, 2)
    except Exception:
        return None


def cmd_status(_args: argparse.Namespace) -> int:
    state = load_json(SYNC_STATE_PATH, {})
    radar = load_json(RADAR_REPORT_PATH, {})
    paper_radar = load_json(PAPER_RADAR_PATH, {})
    health = load_json(FEED_HEALTH_PATH, {"feeds": {}})
    quarantine = load_json(QUARANTINE_PATH, {"items": []})
    repos_count = sum(1 for d in REPOS_DIR.iterdir() if d.is_dir()) if REPOS_DIR.exists() else 0

    history_count = sum(1 for _ in HISTORY_DIR.glob("*.md")) if HISTORY_DIR.exists() else 0
    trend_db_rows = 0
    if TREND_DB_PATH.exists():
        try:
            with sqlite3.connect(TREND_DB_PATH) as conn:
                row = conn.execute("SELECT COUNT(*) FROM trends").fetchone()
                trend_db_rows = int(row[0]) if row else 0
        except Exception:
            trend_db_rows = 0

    feeds_map = health.get("feeds") or {}
    healthy_feeds = sum(1 for v in feeds_map.values() if v.get("status") in {"HEALTHY", "SLOW"})
    degraded_feeds = sum(1 for v in feeds_map.values() if v.get("status") in {"DEGRADED", "DEAD"})

    out = {
        "vault_root": str(VAULT_ROOT),
        "repos_count": repos_count,
        "last_radar_check": state.get("last_radar_check"),
        "radar_stale_hours": _stale_hours(state.get("last_radar_check")),
        "last_paper_check": state.get("last_paper_check"),
        "paper_stale_hours": _stale_hours(state.get("last_paper_check")),
        "last_repo_sync": state.get("last_repo_sync"),
        "repo_sync_stale_hours": _stale_hours(state.get("last_repo_sync")),
        "seen_conversations_count": len(state.get("seen_conversations", [])),
        "new_candidates_count": len(radar.get("candidates", [])),
        "domains_count": omni_radar.DOMAINS_COUNT,
        "feeds_succeeded": paper_radar.get("feeds_succeeded", 0),
        "feeds_total": omni_radar.TOTAL_RADAR_FEEDS,
        "healthy_feeds": healthy_feeds,
        "degraded_feeds": degraded_feeds,
        "daily_papers_count": paper_radar.get("total_papers", 0),
        "total_signals_count": paper_radar.get("total_signals", 0),
        "history_files_count": history_count,
        "trend_db_rows": trend_db_rows,
        "trend_db_path": str(TREND_DB_PATH),
        "daily_brief_path": str(DAILY_BRIEF_PATH),
        "leaderboard_path": str(LEADERBOARD_PATH),
        "quarantine_count": len(quarantine.get("items", [])),
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def cmd_scan(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}"}))
        return 1
    report = scan_directory(target, include_security_fixtures=args.include_fixtures)
    if args.out:
        save_json_atomic(Path(args.out), report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 2 if report["verdict"] == "REJECT" else 0


def cmd_discover(_args: argparse.Namespace) -> int:
    existing = {d.name.lower().replace("__", "/") for d in REPOS_DIR.iterdir() if d.is_dir()} if REPOS_DIR.exists() else set()
    queries = [
        "topic:agent-skills stars:>500",
        '"SKILL.md" research OR enterprise OR security OR council stars:>200',
    ]
    seen_candidates: dict[str, dict] = {}
    errors: list[str] = []

    for q in queries:
        url = "https://api.github.com/search/repositories?q=" + urllib.parse.quote(q) + "&sort=stars&order=desc&per_page=10"
        try:
            data = gh_get_json(url)
            for item in data.get("items", []):
                fn = item.get("full_name", "")
                if not fn or fn.lower() in existing or fn in seen_candidates:
                    continue
                if any(blk in fn.lower() for blk in BLOCKED_REPO_PATTERNS):
                    continue
                seen_candidates[fn] = {
                    "repo": fn,
                    "stars": item.get("stargazers_count", 0),
                    "pushed_at": (item.get("pushed_at") or "")[:10],
                    "description": (item.get("description") or "")[:140],
                    "html_url": item.get("html_url", ""),
                }
        except Exception as exc:
            errors.append(f"{q}: {exc}")

    ranked = sorted(seen_candidates.values(), key=lambda x: x["stars"], reverse=True)
    for cand in ranked[:5]:
        try:
            tree = gh_get_json(f"https://api.github.com/repos/{cand['repo']}/git/trees/HEAD?recursive=1")
            skill_paths = [t["path"] for t in tree.get("tree", []) if t.get("path", "").lower().endswith("skill.md")]
            cand["skill_md_count"] = len(skill_paths)
            cand["sample_skills"] = skill_paths[:5]
        except Exception:
            cand["skill_md_count"] = -1

    report = {
        "discovered_at": utc_now_iso(),
        "existing_repos_count": len(existing),
        "candidates": ranked[:15],
        "errors": errors,
    }
    save_json_atomic(RADAR_REPORT_PATH, report)

    state = load_json(SYNC_STATE_PATH, {"seen_conversations": []})
    state["last_radar_check"] = utc_now_iso()
    save_json_atomic(SYNC_STATE_PATH, state)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cmd_papers(_args: argparse.Namespace) -> int:
    rc, summary = omni_radar.run_omni_radar()
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return rc


def cmd_search_trends(args: argparse.Namespace) -> int:
    out = omni_radar.search_trends(
        query=args.query,
        limit=args.limit,
        category=args.category,
        domain=getattr(args, "domain", ""),
    )
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 1 if out.get("error") else 0


def cmd_rankings(_args: argparse.Namespace) -> int:
    if not PAPER_RADAR_PATH.exists() or not LEADERBOARD_PATH.exists():
        rc, _ = omni_radar.run_omni_radar()
        if rc != 0:
            return rc
    data = load_json(PAPER_RADAR_PATH, {})
    print(json.dumps({
        "fetched_at": data.get("fetched_at"),
        "leaderboard_path": str(LEADERBOARD_PATH),
        "helm_top5": data.get("helm_capabilities", [])[:5],
        "swebench_verified_top5": (data.get("swebench_lb") or {}).get("Verified", [])[:5],
        "aider_polyglot_top5": data.get("aider_polyglot_lb", [])[:5],
        "evalplus_top5": data.get("evalplus_lb", [])[:5],
        "tabarena_top5": data.get("tabarena_lb", [])[:5],
        "gifteval_top5": data.get("gifteval_ts_lb", [])[:5],
        "openrouter_newest5": data.get("openrouter_models", [])[:5],
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_audit_feeds(_args: argparse.Namespace) -> int:
    rc, report = omni_radar.run_audit_feeds()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return rc


def cmd_topic(args: argparse.Namespace) -> int:
    report = omni_radar.run_topic_radar(args.query, limit=args.limit, save_brief=args.save)
    if args.markdown:
        print(report["markdown_brief"])
    else:
        out = {k: v for k, v in report.items() if k != "markdown_brief"}
        print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if any(report["summary_counts"].values()) else 1


def _run_hidden(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    kwargs.setdefault("capture_output", True)
    kwargs.setdefault("text", True)
    if NO_WINDOW_FLAGS:
        kwargs.setdefault("creationflags", NO_WINDOW_FLAGS)
    return subprocess.run(cmd, **kwargs)


def _pull_and_scan_repo(repo_dir: Path) -> dict:
    name = repo_dir.name
    if name == "local__splus-master-skills" or not (repo_dir / ".git").exists():
        return {"repo": name, "status": "skipped"}

    st = _run_hidden(["git", "-C", str(repo_dir), "status", "--porcelain"], timeout=10)
    if st.returncode != 0 or st.stdout.strip():
        return {"repo": name, "status": "dirty_skipped"}

    head_before = _run_hidden(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], timeout=10).stdout.strip()
    pull = _run_hidden(["git", "-C", str(repo_dir), "pull", "--ff-only"], timeout=20)
    if pull.returncode != 0:
        return {"repo": name, "status": "pull_error", "err": pull.stderr.strip()[:120]}

    head_after = _run_hidden(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], timeout=10).stdout.strip()
    if head_after == head_before:
        return {"repo": name, "status": "up_to_date"}

    scan_res = scan_directory(repo_dir, include_security_fixtures=False)
    if scan_res["verdict"] == "REJECT":
        _run_hidden(["git", "-C", str(repo_dir), "reset", "--hard", head_before], timeout=10)
        return {"repo": name, "status": "ROLLED_BACK_MALICIOUS_UPSTREAM", "scan": scan_res}

    return {"repo": name, "status": "updated", "verdict": scan_res["verdict"]}


def cmd_sync_trusted(_args: argparse.Namespace) -> int:
    repo_dirs = sorted(d for d in REPOS_DIR.iterdir() if d.is_dir()) if REPOS_DIR.exists() else []
    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_pull_and_scan_repo, repo_dirs):
            results.append(res)

    updated = [r["repo"] for r in results if r["status"] == "updated"]
    rolled_back = [r for r in results if r["status"] == "ROLLED_BACK_MALICIOUS_UPSTREAM"]

    if rolled_back:
        quarantine = load_json(QUARANTINE_PATH, {"items": []})
        for rb in rolled_back:
            quarantine["items"].append({
                "repo": rb["repo"].replace("__", "/"),
                "reason": "UPSTREAM_PULL_REJECTED_AND_ROLLED_BACK",
                "scan": rb.get("scan"),
                "quarantined_at": utc_now_iso(),
            })
        save_json_atomic(QUARANTINE_PATH, quarantine)

    rebuilt = False
    if updated:
        env = dict(os.environ)
        env.setdefault("SKILLS_VAULT_DIR", str(VAULT_ROOT))
        if not env.get("PYTHONPYCACHEPREFIX") and (VAULT_ROOT.parent / ".cache").exists():
            env["PYTHONPYCACHEPREFIX"] = str(VAULT_ROOT.parent / ".cache" / "pycache")
        b = _run_hidden([sys.executable, "-B", str(SCRIPTS_DIR / "build_catalog.py")], env=env)
        s = _run_hidden([sys.executable, "-B", str(SCRIPTS_DIR / "sync_plugins.py")], env=env)
        rebuilt = (b.returncode == 0 and s.returncode == 0)

    state = load_json(SYNC_STATE_PATH, {"seen_conversations": []})
    state["last_repo_sync"] = utc_now_iso()
    save_json_atomic(SYNC_STATE_PATH, state)

    print(json.dumps({
        "synced_at": utc_now_iso(),
        "checked": len(results),
        "updated_count": len(updated),
        "updated": updated,
        "rolled_back_count": len(rolled_back),
        "rebuilt_catalog": rebuilt,
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_import_safe(args: argparse.Namespace) -> int:
    repo = args.repo.strip()
    if "/" not in repo:
        print(json.dumps({"error": "Repo must be <owner>/<repo>"}))
        return 1
    if any(blk in repo.lower() for blk in BLOCKED_REPO_PATTERNS):
        print(json.dumps({"verdict": "REJECT", "reason": f"Blocklisted offensive/non-skill pattern: {repo}"}))
        return 2

    folder_name = repo.replace("/", "__")
    dest_dir = REPOS_DIR / folder_name
    stage_dir = STAGING_DIR / folder_name
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    if stage_dir.exists():
        shutil.rmtree(stage_dir, ignore_errors=True)

    clone_url = f"https://github.com/{repo}.git"
    res = _run_hidden(
        ["git", "clone", "--depth", "1", "--single-branch", clone_url, str(stage_dir)],
        timeout=120,
    )
    if res.returncode != 0:
        shutil.rmtree(stage_dir, ignore_errors=True)
        print(json.dumps({"error": "git clone failed", "stderr": res.stderr[-500:]}))
        return 1

    scan_res = scan_directory(stage_dir, include_security_fixtures=False)
    if scan_res["verdict"] == "REJECT" or scan_res["skill_md_count"] == 0:
        quarantine = load_json(QUARANTINE_PATH, {"items": []})
        reason = "CRITICAL_SECURITY_FINDINGS" if scan_res["verdict"] == "REJECT" else "NO_SKILL_MD_FOUND"
        quarantine["items"].append({
            "repo": repo,
            "reason": reason,
            "scan": scan_res,
            "quarantined_at": utc_now_iso(),
        })
        save_json_atomic(QUARANTINE_PATH, quarantine)
        shutil.rmtree(stage_dir, ignore_errors=True)
        print(json.dumps({"verdict": "REJECT", "reason": reason, "scan": scan_res}, indent=2, ensure_ascii=False))
        return 2

    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.move(str(stage_dir), str(dest_dir))
    print(json.dumps({"verdict": scan_res["verdict"], "installed": str(dest_dir), "scan": scan_res}, indent=2, ensure_ascii=False))
    return 0


def cmd_auto_refresh(_args: argparse.Namespace) -> int:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    rc_disc = 0
    rc_papers = 0
    rc_sync = 0
    try:
        rc_disc = cmd_discover(argparse.Namespace())
    except Exception as exc:
        rc_disc = 1
        with RADAR_LOG_PATH.open("a", encoding="utf-8") as logf:
            logf.write(f"[{utc_now_iso()}] discover error={exc}\n")

    try:
        rc_papers = cmd_papers(argparse.Namespace())
    except Exception as exc:
        rc_papers = 1
        with RADAR_LOG_PATH.open("a", encoding="utf-8") as logf:
            logf.write(f"[{utc_now_iso()}] papers error={exc}\n")

    state = load_json(SYNC_STATE_PATH, {})
    sync_age = _stale_hours(state.get("last_repo_sync"))
    if sync_age is None or sync_age >= 48.0:
        try:
            rc_sync = cmd_sync_trusted(argparse.Namespace())
        except Exception as exc:
            rc_sync = 1
            with RADAR_LOG_PATH.open("a", encoding="utf-8") as logf:
                logf.write(f"[{utc_now_iso()}] sync-trusted error={exc}\n")

    with RADAR_LOG_PATH.open("a", encoding="utf-8") as logf:
        logf.write(f"[{utc_now_iso()}] auto-refresh discover={rc_disc} papers={rc_papers} sync_trusted={rc_sync}\n")
    return 0 if (rc_disc == 0 or rc_papers == 0) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Skills Vault v6.2 47-Feed 8-Domain Radar, Topic Engine, AI Leaderboard & OWASP AST10 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show instant sync, 47-feed & FTS5 radar status")

    p_scan = sub.add_parser("scan", help="Scan a directory for OWASP AST10 skill threats")
    p_scan.add_argument("target", help="Directory path to scan")
    p_scan.add_argument("--include-fixtures", action="store_true", help="Also scan tests/fixtures dirs")
    p_scan.add_argument("--out", help="Write JSON report to file")

    sub.add_parser("discover", help="Query GitHub public API for trending unseen skill repos")
    sub.add_parser("papers", help="Fetch 47-Feed 8-Domain Radar & update AI_MODEL_LEADERBOARD + 90d FTS5 DB")
    sub.add_parser("rankings", help="Show All-Modality AI Model Ranking summary & leaderboard path")
    sub.add_parser("audit-feeds", help="Self-audit health & latency across all 47 feeds / 8 domains")

    p_topic = sub.add_parser("topic", help="Live multi-angle topic synthesis across OpenAlex/arXiv/S2/HF/Kaggle/GitHub + 90d FTS5")
    p_topic.add_argument("query", help="Topic, paper, model, or domain keywords")
    p_topic.add_argument("--limit", type=int, default=5, help="Max items per source (default 5)")
    p_topic.add_argument("--save", action="store_true", help="Save Markdown brief to index/topic_briefs/")
    p_topic.add_argument("--markdown", action="store_true", help="Print Markdown synthesis instead of JSON")

    p_st = sub.add_parser("search-trends", help="Search 90-day FTS5 radar_history.db trend memory")
    p_st.add_argument("query", help="FTS5 query string (e.g. 'Claude OR Qwen' or 'Việt Nam')")
    p_st.add_argument("--limit", type=int, default=10, help="Max results (default 10)")
    p_st.add_argument("--category", default="", help="Optional category substring filter")
    p_st.add_argument("--domain", default="", help="Optional domain filter (e.g. ai_rankings, vietnam_all, science_biomed)")

    sub.add_parser("sync-trusted", help="Safe ff-only git pull of trusted repos with AST10 auto-rollback")

    p_imp = sub.add_parser("import-safe", help="Clone to staging, AST10 scan, and install only if safe")
    p_imp.add_argument("repo", help="GitHub repo <owner>/<repo>")

    sub.add_parser("auto-refresh", help="Full automatic radar: GitHub + 47-Feed Radar (24h) + Safe Repo Sync (48h)")

    args = parser.parse_args()
    dispatch = {
        "status": cmd_status,
        "scan": cmd_scan,
        "discover": cmd_discover,
        "papers": cmd_papers,
        "rankings": cmd_rankings,
        "audit-feeds": cmd_audit_feeds,
        "topic": cmd_topic,
        "search-trends": cmd_search_trends,
        "sync-trusted": cmd_sync_trusted,
        "import-safe": cmd_import_safe,
        "auto-refresh": cmd_auto_refresh,
    }
    return dispatch[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
