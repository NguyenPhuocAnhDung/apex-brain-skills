#!/usr/bin/env pwsh
<#
.SYNOPSIS
  Cross-Platform Windows Bootstrap for Apex Brain Skills (Sovereign Apex OS v6.0)
  100% Free, Zero-Secrets, Silent pythonw.exe Background Radar (38 Feeds / 8 Domains + 90d FTS5)
#>
[CmdletBinding()]
param(
    [string]$SkillsVaultDir = $(if ($env:SKILLS_VAULT_DIR) { $env:SKILLS_VAULT_DIR } elseif (Test-Path 'D:\antigravity') { 'D:\antigravity\skills-vault' } else { Join-Path $HOME 'skills-vault' }),
    [string]$PluginDir = $(if ($env:ANTIGRAVITY_PLUGIN_DIR) { $env:ANTIGRAVITY_PLUGIN_DIR } else { Join-Path $HOME '.gemini\config\plugins\skills-vault-gateway' }),
    [switch]$RegisterDailyTask
)

$ErrorActionPreference = 'Stop'
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "[1/5] Preparing vault at $SkillsVaultDir ..."
foreach ($sub in @('repos', 'logs', 'index', 'index\history', 'curated-packs')) {
    New-Item -ItemType Directory -Force -Path (Join-Path $SkillsVaultDir $sub) | Out-Null
}

Copy-Item -Recurse -Force (Join-Path $RepoDir 'gateway') $SkillsVaultDir
Copy-Item -Recurse -Force (Join-Path $RepoDir 'sovereign-memory') $SkillsVaultDir
Copy-Item -Recurse -Force (Join-Path $RepoDir 'scripts') $SkillsVaultDir

$env:SKILLS_VAULT_DIR = $SkillsVaultDir
$cacheParent = Split-Path -Parent $SkillsVaultDir
$pyCache = Join-Path $cacheParent '.cache\pycache'
New-Item -ItemType Directory -Force -Path $pyCache | Out-Null
$env:PYTHONPYCACHEPREFIX = $pyCache

Write-Host "[2/5] Installing Antigravity gateway plugin & silent Windows hooks -> $PluginDir ..."
New-Item -ItemType Directory -Force -Path $PluginDir | Out-Null
if (-not (Test-Path (Join-Path $PluginDir 'plugin.json'))) {
    Copy-Item (Join-Path $RepoDir 'plugin-template\plugin.json') (Join-Path $PluginDir 'plugin.json')
}
if (-not (Test-Path (Join-Path $PluginDir 'hooks.json'))) {
    $hookTpl = Get-Content -Raw (Join-Path $RepoDir 'plugin-template\hooks.windows.json')
    $hookTpl = $hookTpl.Replace('__VAULT_ROOT__', $SkillsVaultDir.Replace('\', '\\'))
    Set-Content -Path (Join-Path $PluginDir 'hooks.json') -Value $hookTpl -Encoding UTF8
}

Write-Host "[3/5] Running Zero-Trust OWASP AST10 scan on gateway & sovereign-memory ..."
python -B (Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py') scan (Join-Path $SkillsVaultDir 'gateway')
if ($LASTEXITCODE -ne 0) { throw "Gateway security scan failed!" }
python -B (Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py') scan (Join-Path $SkillsVaultDir 'sovereign-memory')
if ($LASTEXITCODE -ne 0) { throw "Sovereign-memory security scan failed!" }

Write-Host "[4/5] Running initial 38-Feed 8-Domain Radar, AI Model Leaderboard & Audit ..."
python -B (Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py') papers
python -B (Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py') audit-feeds

Write-Host "[5/5] Verifying status & optional silent pythonw.exe 07:00 scheduler ..."
python -B (Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py') status

if ($RegisterDailyTask) {
    $pyExe = (Get-Command python -ErrorAction Stop).Source
    $pythonw = Join-Path (Split-Path -Parent $pyExe) 'pythonw.exe'
    $bgExe = if (Test-Path $pythonw) { $pythonw } else { $pyExe }
    $syncScript = Join-Path $SkillsVaultDir 'scripts\vault_auto_sync.py'
    $taskAction = "`"$bgExe`" -B `"$syncScript`" auto-refresh"
    schtasks /Create /TN "AntigravityVaultDailyRadar" /SC DAILY /ST 07:00 /TR $taskAction /F | Out-Null
    Write-Host "[OK] Registered silent daily 07:00 task: AntigravityVaultDailyRadar"
}

Write-Host "Done! Sovereign Apex OS v6.0 is live on Windows."
