#!/usr/bin/env python3
"""Antigravity SessionStart/PreInvocation hook: <50ms always-on council + background Daily Paper & GitHub radar."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(os.environ["SKILLS_VAULT_DIR"]) if os.environ.get("SKILLS_VAULT_DIR") else Path(__file__).resolve().parent.parent
if not os.environ.get("PYTHONPYCACHEPREFIX") and (VAULT_ROOT.parent / ".cache").exists():
    os.environ["PYTHONPYCACHEPREFIX"] = str(VAULT_ROOT.parent / ".cache" / "pycache")
INDEX_DIR = VAULT_ROOT / "index"
SYNC_STATE_PATH = INDEX_DIR / "sync_state.json"
RADAR_REPORT_PATH = INDEX_DIR / "radar_report.json"
PAPER_RADAR_PATH = INDEX_DIR / "paper_trend_radar.json"
DAILY_BRIEF_PATH = INDEX_DIR / "DAILY_TREND_BRIEF.md"
LEADERBOARD_PATH = INDEX_DIR / "AI_MODEL_LEADERBOARD.md"
AUTO_SYNC_SCRIPT = VAULT_ROOT / "scripts" / "vault_auto_sync.py"
RADAR_TTL_SECONDS = 86400  # 24 hours
MAX_SEEN_CONVERSATIONS = 100


def load_json_safe(path: Path, default: dict) -> dict:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return dict(default)


def save_json_atomic(path: Path, payload: dict) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    except Exception:
        pass


def _is_stale(ts_str: str, now: datetime) -> bool:
    if not ts_str:
        return True
    try:
        return (now - datetime.fromisoformat(ts_str)).total_seconds() >= RADAR_TTL_SECONDS
    except Exception:
        return True


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        payload = {}

    conv_id = str(payload.get("conversationId") or "").strip()
    state = load_json_safe(SYNC_STATE_PATH, {"last_radar_check": "", "last_paper_check": "", "seen_conversations": []})
    seen = [str(c) for c in state.get("seen_conversations", []) if c]

    now = datetime.now(timezone.utc)
    needs_refresh = _is_stale(state.get("last_radar_check") or "", now) or _is_stale(state.get("last_paper_check") or "", now)

    state_dirty = False
    if needs_refresh and AUTO_SYNC_SCRIPT.exists():
        iso_now = now.replace(microsecond=0).isoformat()
        state["last_radar_check"] = iso_now
        state["last_paper_check"] = iso_now
        state_dirty = True
        try:
            env = dict(os.environ)
            env.setdefault("SKILLS_VAULT_DIR", str(VAULT_ROOT))
            if not env.get("PYTHONPYCACHEPREFIX") and (VAULT_ROOT.parent / ".cache").exists():
                env["PYTHONPYCACHEPREFIX"] = str(VAULT_ROOT.parent / ".cache" / "pycache")
            flags = 0
            if os.name == "nt":
                flags = (
                    getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                    | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
                )
            pw = Path(sys.executable).with_name("pythonw.exe")
            bg_exe = str(pw) if pw.exists() else sys.executable
            subprocess.Popen(
                [bg_exe, "-B", str(AUTO_SYNC_SCRIPT), "auto-refresh"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                env=env,
                creationflags=flags,
                close_fds=True,
            )
        except Exception:
            pass

    inject = False
    if not conv_id or conv_id not in seen:
        inject = True
        if conv_id:
            seen.append(conv_id)
            state["seen_conversations"] = seen[-MAX_SEEN_CONVERSATIONS:]
            state_dirty = True

    if state_dirty:
        save_json_atomic(SYNC_STATE_PATH, state)

    if not inject:
        sys.stdout.write("{}")
        return 0

    radar = load_json_safe(RADAR_REPORT_PATH, {})
    papers = load_json_safe(PAPER_RADAR_PATH, {})
    paper_date = (papers.get("fetched_at") or state.get("last_paper_check") or "updating")[:10]
    feeds_ok = papers.get("feeds_succeeded", 0)
    signals_count = papers.get("total_signals", papers.get("total_papers", 0))
    cand_count = len(radar.get("candidates", []))
    msg = (
        f"[Vault v6.1 44-Feed 8-Domain Radar & All-Modality AI Leaderboard Active | Feeds: {feeds_ok}/44 ({paper_date}) | Signals: {signals_count} | "
        f"GitHub Candidates: {cand_count} | Brief: {DAILY_BRIEF_PATH} | Leaderboard: {LEADERBOARD_PATH} | "
        "Memory: vault_auto_sync.py search-trends \"<query>\" [--domain ...] | Self-Audit: vault_auto_sync.py audit-feeds] "
        "Always enforce Rule 0 without user commands: "
        "(1) Read/reference Daily Trend Brief + AI_MODEL_LEADERBOARD.md + search 90d FTS5 archive (`search-trends`) + run live `search_web` & `universal-tech-tool-researcher` for fresh gaps/laws/models/SOTA; "
        "(2) Convene Adversarial Expert Council (`adversarial-expert-council-war-room` — 40 Enterprise Org / 35 Academic NCKH GS-PGS-TS seats, 7 deep axes); "
        "(3) Apply 10-Modality Zero-Leakage AI (`multimodal-ai-data-engineering-q1-gap-mastery` + `references/10-modality-playbooks.md`); "
        "(4) Enforce Living Domain-Brain Loop & OWASP AST10 Security Gate (`vault_auto_sync.py scan`)."
    )
    sys.stdout.write(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
