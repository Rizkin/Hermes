<#
vault-sync.ps1 - commit and push ONLY the Shadow_work/ export folder of the Obsidian vault, without Obsidian.

Safety rules:
  * Skips while Obsidian is running (the obsidian-git plugin handles pushes then, and two writers would race).
  * Skips if git has an index.lock.
  * Leak-scans Shadow_work/ first (in WSL); a hit aborts the commit.
  * Stages Shadow_work/ only (never Shadow_work/.obsidian, never any other vault file) and commits with a pathspec,
    so other uncommitted notes stay for obsidian-git.
  * Never force-pushes. If the remote moved, it merges (no rebase) and retries once; any conflict aborts and is logged.
Log: %LOCALAPPDATA%\shadow-vault-sync.log
#>
param(
    [string]$VaultPath = "C:\Users\rizwa\Documents\ObsidianVault",
    [switch]$IgnoreObsidian,   # for tests only
    [switch]$SkipScan          # for tests only
)
$log = Join-Path $env:LOCALAPPDATA "shadow-vault-sync.log"
function Log($m) { "$((Get-Date).ToString('s')) $m" | Add-Content -Path $log -Encoding utf8 }
$ErrorActionPreference = "Continue"

if (-not $IgnoreObsidian -and (Get-Process -Name Obsidian -ErrorAction SilentlyContinue)) { Log "skip: Obsidian is running"; exit 0 }
if (Test-Path (Join-Path $VaultPath ".git\index.lock")) { Log "skip: git index.lock present"; exit 0 }
$sw = Join-Path $VaultPath "Shadow_work"
if (-not (Test-Path $sw)) { Log "skip: no Shadow_work folder"; exit 0 }

$pathspec = @("--", "Shadow_work", ":(exclude)Shadow_work/.obsidian")
$changes = git -C $VaultPath status --porcelain @pathspec
if (-not $changes) { Log "nothing to commit"; exit 0 }

if (-not $SkipScan) {
    $wslPath = (wsl -e wslpath -a $sw).Trim()
    $out = wsl -e python3 /home/rizwa/.local/bin/shadow-leak-scan $wslPath --soul-head /home/rizwa/.hermes/profiles/shadow/SOUL.md
    if ($LASTEXITCODE -ne 0) { Log "ABORT: leak scan hit in Shadow_work ($($out -join ' | '))"; exit 2 }
}

git -C $VaultPath add @pathspec | Out-Null
git -C $VaultPath commit -q -m "Shadow_work export $(Get-Date -Format 'yyyy-MM-dd HH:mm')" @pathspec 2>&1 | ForEach-Object { Log "commit: $_" }
$push = git -C $VaultPath push 2>&1
if ($LASTEXITCODE -ne 0) {
    Log "push rejected, merging once: $($push -join ' ')"
    git -C $VaultPath pull --no-rebase --no-edit 2>&1 | ForEach-Object { Log "pull: $_" }
    if ($LASTEXITCODE -ne 0) { Log "ABORT: pull/merge failed; resolve by hand"; exit 3 }
    $push = git -C $VaultPath push 2>&1
    if ($LASTEXITCODE -ne 0) { Log "ABORT: push failed again: $($push -join ' ')"; exit 4 }
}
Log "pushed: $((git -C $VaultPath log -1 --format='%h %s'))"
exit 0
