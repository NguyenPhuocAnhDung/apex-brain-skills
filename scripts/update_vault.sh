#!/usr/bin/env bash
# Continuous Skills Vault Updater: pulls latest commits, clones newly registered Tier S+ repos,
# rebuilds SQLite FTS5 catalog + curated packs + Antigravity gateway plugin, and logs sync history.
set -euo pipefail

VAULT_ROOT="${SKILLS_VAULT_DIR:-/data/quyhv/data/skills-vault}"
LOG_DIR="${VAULT_ROOT}/logs"
HISTORY_FILE="${LOG_DIR}/sync_history.jsonl"
mkdir -p "$LOG_DIR"

TS_START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "[SkillsVault Sync] Starting continuous update at ${TS_START} ..."

CLONE_WORKERS="${CLONE_WORKERS:-8}" python3 "${VAULT_ROOT}/scripts/clone_repos.py"
python3 "${VAULT_ROOT}/scripts/build_catalog.py"

TS_END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 - "$VAULT_ROOT" "$HISTORY_FILE" "$TS_START" "$TS_END" <<'PY'
import json
import sqlite3
import sys
from pathlib import Path

vault = Path(sys.argv[1])
history_file = Path(sys.argv[2])
ts_start, ts_end = sys.argv[3], sys.argv[4]

manifest = json.loads((vault / "manifest.json").read_text(encoding="utf-8"))
catalog = json.loads((vault / "index" / "catalog.json").read_text(encoding="utf-8"))

rec = {
    "ts_start": ts_start,
    "ts_end": ts_end,
    "total_repos": manifest.get("total_repos"),
    "ok_count": manifest.get("ok_count"),
    "failed_count": manifest.get("failed_count"),
    "total_indexed": catalog.get("total_indexed"),
    "curated_matched": catalog.get("curated_matched"),
    "curated_target": catalog.get("curated_target"),
}
with history_file.open("a", encoding="utf-8") as fh:
    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
print("[SkillsVault Sync] Summary:", json.dumps(rec))
PY
