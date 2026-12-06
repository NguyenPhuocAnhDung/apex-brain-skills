#!/usr/bin/env bash
# Portable Clean-Room Bootstrap for Apex Brain Skills (Sovereign Apex OS v6.0)
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SKILLS_VAULT_DIR="${SKILLS_VAULT_DIR:-$HOME/skills-vault}"
PLUGIN_DIR="${ANTIGRAVITY_PLUGIN_DIR:-$HOME/.gemini/config/plugins/skills-vault-gateway}"

echo "[1/5] Preparing vault at ${SKILLS_VAULT_DIR} ..."
mkdir -p "${SKILLS_VAULT_DIR}/repos" "${SKILLS_VAULT_DIR}/logs" "${SKILLS_VAULT_DIR}/knowledge-radar/history"

cp -r "${REPO_DIR}/gateway" "${SKILLS_VAULT_DIR}/"
cp -r "${REPO_DIR}/sovereign-memory" "${SKILLS_VAULT_DIR}/"
cp -r "${REPO_DIR}/scripts" "${SKILLS_VAULT_DIR}/"
chmod +x "${SKILLS_VAULT_DIR}/scripts/"*.py "${SKILLS_VAULT_DIR}/scripts/"*.sh

echo "[2/5] Installing sanitized Antigravity plugin templates -> ${PLUGIN_DIR} ..."
mkdir -p "${PLUGIN_DIR}"
if [[ ! -f "${PLUGIN_DIR}/plugin.json" ]]; then
  cp "${REPO_DIR}/plugin-template/plugin.json" "${PLUGIN_DIR}/plugin.json"
fi
if [[ ! -f "${PLUGIN_DIR}/hooks.json" ]]; then
  sed "s|\$HOME/skills-vault|${SKILLS_VAULT_DIR}|g" "${REPO_DIR}/plugin-template/hooks.json" > "${PLUGIN_DIR}/hooks.json"
fi

echo "[3/5] Cloning 73 verified first-party Tier S+ repositories (0 aggregators) ..."
python3 "${SKILLS_VAULT_DIR}/scripts/clone_repos.py"

echo "[4/5] Building SQLite FTS5 catalog (407 curated skills / 11 packs) & syncing plugin ..."
python3 "${SKILLS_VAULT_DIR}/scripts/build_catalog.py"

echo "[5/5] Running Zero-Trust OWASP AST10 Scan & initial 38-Feed 8-Domain Radar ..."
python3 "${SKILLS_VAULT_DIR}/scripts/vault_auto_sync.py" scan "${SKILLS_VAULT_DIR}/gateway"
python3 "${SKILLS_VAULT_DIR}/scripts/vault_auto_sync.py" scan "${SKILLS_VAULT_DIR}/sovereign-memory"
python3 "${SKILLS_VAULT_DIR}/scripts/vault_auto_sync.py" papers
python3 "${SKILLS_VAULT_DIR}/scripts/vault_auto_sync.py" audit-feeds
python3 "${SKILLS_VAULT_DIR}/scripts/skillctl.py" stats

echo "Done! Apex Brain Skills v6.0 is live."
