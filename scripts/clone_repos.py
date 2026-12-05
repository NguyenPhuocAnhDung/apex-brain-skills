#!/usr/bin/env python3
"""Clone or update all Tier S+ multi-industry GitHub skill repositories in parallel into ~/skills-vault/repos."""

from __future__ import annotations

import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("SKILLS_VAULT_DIR", Path.home() / "skills-vault"))
REPOS_DIR = VAULT_ROOT / "repos"
MANIFEST_PATH = VAULT_ROOT / "manifest.json"

REPO_GROUPS: dict[str, list[str]] = {
    "coding_agentic_qa_tokens": [
        "mattpocock/skills",
        "obra/superpowers",
        "affaan-m/ECC",
        "multica-ai/andrej-karpathy-skills",
        "anthropics/skills",
        "DietrichGebert/ponytail",
        "Graphify-Labs/graphify",
        "garrytan/gstack",
        "JuliusBrussee/caveman",
        "addyosmani/agent-skills",
        "colbymchenry/codegraph",
        "mksglu/context-mode",
        "vercel-labs/agent-skills",
        "vercel-labs/skills",
        "openai/skills",
        "google-gemini/gemini-skills",
        "anthropics/claude-cookbooks",
        "github/awesome-copilot",
    ],
    "multiagent_context_orchestration": [
        "msitarzewski/agency-agents",
        "wshobson/agents",
        "muratcankoylan/Agent-Skills-for-Context-Engineering",
        "pydantic/skills",
        "crewAIInc/skills",
    ],
    "enterprise_architecture_cloud_security": [
        "cloudflare/security-audit-skill",
        "alirezarezvani/claude-skills",
        "trailofbits/skills",
        "cloudflare/skills",
        "microsoft/skills",
        "hashicorp/agent-skills",
        "NVIDIA/SkillSpector",
        "cisco-ai-defense/skill-scanner",
        "snyk/agent-scan",
    ],
    "data_analytics_databases": [
        "supabase/agent-skills",
        "timescale/pg-aiguide",
        "dbt-labs/dbt-agent-skills",
        "elastic/agent-skills",
        "ClickHouse/agent-skills",
        "mongodb/agent-skills",
        "redis/agent-skills",
        "neondatabase/agent-skills",
    ],
    "ui_ux_apps_diagrams_humanizer": [
        "nextlevelbuilder/ui-ux-pro-max-skill",
        "Leonxlnx/taste-skill",
        "pbakaus/impeccable",
        "cathrynlavery/diagram-design",
        "blader/humanizer",
        "emilkowalski/skills",
        "expo/skills",
        "flutter/agent-plugins",
    ],
    "deep_research_scientific": [
        "mvanhorn/last30days-skill",
        "K-Dense-AI/scientific-agent-skills",
        "Ar9av/PaperOrchestra",
    ],
    "google_antigravity_official": [
        "google/skills",
        "google/elephant-goldfish-model",
        "google/artemis",
        "google-labs-code/stitch-skills",
        "google/agents-cli",
        "google-gemini/demolab",
        "google/mantis",
        "rmyndharis/antigravity-skills",
        "rominirani/antigravity-skills",
        "firebase/agent-skills",
        "jtaroreh/agystack",
        "google/rust-skills",
    ],
    "multi_industry_business_growth_legal_finance": [
        "coreyhaines31/marketingskills",
        "CaseMark/skills",
        "ternary-ai/skills",
        "phuryn/pm-skills",
        "anthropics/knowledge-work-plugins",
        "stripe/ai",
    ],
    "live_research_intelligence_ai_ml": [
        "Panniantong/Agent-Reach",
        "Egonex-AI/Understand-Anything",
        "huggingface/skills",
        "Shubhamsaboo/awesome-llm-apps",
    ],
}

REPOS: list[tuple[str, str]] = [
    (category, repo)
    for category, repos in REPO_GROUPS.items()
    for repo in repos
]
assert len(REPOS) == len({r for _, r in REPOS}), "Duplicate repos in REPO_GROUPS"


def _git_env() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_LFS_SKIP_SMUDGE"] = "1"
    return env


def _run_git(args: list[str], timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        env=_git_env(),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def sync_repo(category: str, repo: str) -> dict:
    slug_dir = repo.replace("/", "__")
    target = REPOS_DIR / slug_dir
    url = f"https://github.com/{repo}.git"
    t0 = time.monotonic()
    status = "failed"
    error = ""
    commit = ""

    try:
        if (target / ".git").is_dir():
            res = _run_git(["-C", str(target), "pull", "--ff-only", "--quiet"], timeout=120)
            if res.returncode == 0:
                status = "pull"
            else:
                error = (res.stderr or res.stdout).strip()[:400]
                # Repo exists locally; treat as ok if HEAD resolves
                head = _run_git(["-C", str(target), "rev-parse", "--short", "HEAD"], timeout=15)
                if head.returncode == 0:
                    status = "ok"
                    commit = head.stdout.strip()
        else:
            if target.exists():
                shutil.rmtree(target, ignore_errors=True)
            res = _run_git(
                [
                    "clone",
                    "--depth",
                    "1",
                    "--single-branch",
                    "--filter=blob:limit=2m",
                    "--quiet",
                    url,
                    str(target),
                ],
                timeout=180,
            )
            if res.returncode != 0:
                first_err = (res.stderr or res.stdout).strip()
                shutil.rmtree(target, ignore_errors=True)
                res2 = _run_git(
                    [
                        "clone",
                        "--depth",
                        "1",
                        "--single-branch",
                        "--quiet",
                        url,
                        str(target),
                    ],
                    timeout=180,
                )
                if res2.returncode == 0:
                    status = "ok"
                else:
                    error = ((res2.stderr or res2.stdout).strip() or first_err)[:400]
                    shutil.rmtree(target, ignore_errors=True)
            else:
                status = "ok"

        if status in ("ok", "pull") and not commit and (target / ".git").is_dir():
            head = _run_git(["-C", str(target), "rev-parse", "--short", "HEAD"], timeout=15)
            if head.returncode == 0:
                commit = head.stdout.strip()
    except Exception as exc:  # noqa: BLE001
        error = str(exc)[:400]

    elapsed = round(time.monotonic() - t0, 2)
    return {
        "repo": repo,
        "category": category,
        "dir": str(target),
        "url": url,
        "status": status,
        "commit": commit,
        "elapsed_s": elapsed,
        "error": error,
    }


def main() -> int:
    for sub in ("repos", "scripts", "index", "curated-packs", "gateway/skills", "gateway/rules", "logs"):
        (VAULT_ROOT / sub).mkdir(parents=True, exist_ok=True)

    max_workers = int(os.environ.get("CLONE_WORKERS", "6"))
    results: list[dict] = []
    t_start = time.monotonic()

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(sync_repo, cat, repo): repo for cat, repo in REPOS}
        for fut in concurrent.futures.as_completed(futures):
            rec = fut.result()
            results.append(rec)
            tag = f"[{rec['status'].upper():4s}]"
            extra = f" ({rec['commit']}, {rec['elapsed_s']}s)" if rec["status"] != "failed" else f" -> {rec['error']}"
            print(f"{tag} {rec['repo']}{extra}", flush=True)

    order = {repo: idx for idx, (_, repo) in enumerate(REPOS)}
    results.sort(key=lambda r: order[r["repo"]])

    ok_count = sum(1 for r in results if r["status"] in ("ok", "pull"))
    fail_count = len(results) - ok_count
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "vault_root": str(VAULT_ROOT),
        "total_repos": len(results),
        "ok_count": ok_count,
        "failed_count": fail_count,
        "elapsed_total_s": round(time.monotonic() - t_start, 2),
        "repos": results,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nSummary: {ok_count}/{len(results)} repos ready ({fail_count} failed) in {manifest['elapsed_total_s']}s")
    print(f"Manifest written to {MANIFEST_PATH}")
    return 0 if ok_count >= 50 else 1


if __name__ == "__main__":
    sys.exit(main())
