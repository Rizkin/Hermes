# HANDOVER: Export Shadow_work data into Rizwan's Obsidian vault (for ZCode / Z.ai builder)

> Paste everything below the line into the builder agent running in WSL.
> **Run order:** after the deep-retrospective handover (N0–N4), before Discord D3. If N4 isn't done, stop and say so.
> **Prerequisite (Rizwan, before O2):** the GitHub token in the vault's git remote URL has been revoked and the remote cleaned (see "Security first").

---

## ROLE AND GOAL

Rizwan wants all Shadow_work conversations and project state readable in his **Obsidian vault**. The vault syncs to his **private** GitHub repo `Rizkin/obsidian-vault`. That also gives the data its first **off-laptop copy**; today the only backup sits on the laptop disk.

Build a **one-way export**: Hermes → vault. A script with no LLM reads the shadow profile and writes Markdown notes into one folder of the vault. Obsidian's git plugin then commits and pushes them as usual.

### Facts from a read-only scan (13 Oct 2026; verify before relying on them)

| Item | Value |
|---|---|
| Vault (git-linked) | Windows `C:\Users\rizwa\Documents\ObsidianVault` → WSL `/mnt/c/Users/rizwa/Documents/ObsidianVault` |
| Remote | `github.com/Rizkin/obsidian-vault`, private, branch `main` |
| Sync | Obsidian plugin `obsidian-git`: auto-commit **and** push every 10 min, auto-pull every 10 min and on boot, pull-before-push, merge |
| Vault `.gitignore` | none |
| Core plugins | properties (YAML frontmatter), backlinks, daily notes, templates, tags |
| Other vaults (do **not** use) | `…\ObsidianVault\git_synced` (nested, near-empty), and two under `OneDrive\Documents\Obsidian Vault` |
| Hermes data | conversations in `$P/state.db` (SQLite tables `sessions`, `messages`, `session_model_usage`, …); status in `$P/knowledge/project_context.md`; retrospective candidates `project_context.new.md` plus dated backups (from N4) |

### Security first (Rizwan does this; you verify before O2)
The vault's `origin` URL contains a **plaintext GitHub personal access token**. Rizwan must:
1. Revoke the token: GitHub → Settings → Developer settings → Personal access tokens.
2. Reset the remote **without** a token. In Windows, in the vault folder:
   ```
   git remote set-url origin https://github.com/Rizkin/obsidian-vault.git
   ```
3. Let Git Credential Manager (or obsidian-git's own auth) hold a new token.

You verify with `git -C <vault> remote -v | sed -E 's#//[^@/]+@#//<redacted>@#'`. The URL must contain no `@` credentials. **Never print the token.** If it's still present at O2, stop.

### Ground rules
1. **Gated.** After each phase, show the acceptance output and **stop until Rizwan says "go"**.
2. **Verify, don't invent.** Check the Hermes cron no-agent syntax, the `state.db` schema, and the obsidian-git behaviour against what's actually installed.
3. **One-way only.** The export never reads from the vault into Hermes. The agent gets **no** tool access to the vault, which holds unrelated private notes (health, finance, tasks). Do not add the vault path to any toolset or context.
4. **Read-only on Hermes data.** Open `state.db` in read-only mode (`file:…?mode=ro`). Never modify Hermes files.
5. **Write only inside `<vault>/Shadow_work/`.** Never touch any other vault file, `.obsidian/`, or git state. Never run git in the vault yourself; obsidian-git handles commits.
6. **Never export secrets:** no `.env`, no tokens, no system prompt or SOUL.md text, no tool-call internals, no excluded Avery material (only content already in the knowledge folder or the conversations).
7. Writes use the R1 method for any Hermes config. Never print secrets.

---

## THE FORMAT (proposed; Rizwan approves in O1)

```
Shadow_work/
  _Index.md                         ← dashboard: current status summary, links, recent sessions
  Status/
    Current status.md               ← mirror of live project_context.md (overwritten each sync)
    History/2026-10-13 status.md    ← one note per saved version (from recap's dated backups)
  Sessions/
    2026/10/2026-10-13-1830-a1b2c3.md   ← one note per session (stable name = date-time-shortid)
  Reviews/
    2026-10-14 deep review.md       ← each Opus retrospective + its candidate summary
  Days/
    2026-10-13.md                   ← per-day note: links to that day's sessions and reviews, turn counts
  Reference/
    instructions.md, runbook_selected.md, tool_shelf_sources.md   ← read-only copies (not runbook_full)
  _Sessions.base                    ← optional Obsidian Bases table view, if the Bases core plugin is on
```

**Session note:**
```markdown
---
type: shadow-session
session_id: 20261013_183012_a1b2c3
date: 2026-10-13
start: 2026-10-13T18:30
end: 2026-10-13T19:05
platform: telegram        # telegram | discord-voice | discord-text | cli
mode: talk                # talk | desk, if detectable; else omit
models: [deepseek/deepseek-v4.1-flash]
user_turns: 24
title: "Zaeem 2016, the courtyard"
aliases: ["Zaeem 2016, the courtyard"]
tags: [shadow, shadow/session]
exported_at: 2026-10-13T19:40
---
# 2026-10-13 · Talk (Telegram) · Zaeem 2016, the courtyard
Day: [[Shadow_work/Days/2026-10-13|2026-10-13]] · [[Shadow_work/_Index|Index]]

## Transcript
**Rizwan** · 18:30 (voice)
start

**Shadow** · 18:30
…
```

Rules:
- Only user and assistant turns, with no system prompt, tool calls or tool results. Mark voice-note turns `(voice)`.
- The filename never changes, even if the title does. The title lives in frontmatter, `aliases` and the H1.
- An active session (activity within the last 20 min) is skipped until it's idle. A continued session re-renders its existing note.

**Review note:** frontmatter has these fields:
- `type: shadow-review`
- `trigger: volume|request`
- `model`, `covers_from`, `covers_to`, `cost_usd`
- `status: pending|saved|superseded`, derived from whether the candidate was promoted

The body holds the "What changed since last review" summary, the inferences awaiting confirmation, and a link to the status history note.

**Generated notes:** every generated note starts its body with the line `> Generated by Hermes export. Edits here are overwritten; write your own notes elsewhere and link to these.`

---

## PHASE O0: Verify (read-only)
1. Confirm the vault path, that it's the git-linked one, and the obsidian-git settings above. Confirm `Shadow_work/` doesn't already exist.
2. Read the `state.db` schema: `sessions`, `messages` and `session_model_usage` columns. Work out how to get:
   - title, platform/source, start and end times
   - role, content and timestamp per message
   - models used
   - voice-origin flags
   - how cron, retrospective and gate sessions can be told apart
3. Confirm the Hermes **no-agent cron** syntax (same mechanism as the N-handover gate), and that a no-agent script can write under `/mnt/c/...`. If cron is unsuitable, propose a systemd user timer.
4. Check how WSL writes to `/mnt/c` interact with Obsidian: file-watcher pickup, line endings (use LF), UTF-8 without BOM, file permissions, and filename characters that are invalid on Windows (`:*?"<>|`).
5. Check whether the Bases core plugin is enabled, for the optional `_Sessions.base`.
6. List the sessions that currently exist. Classify each as real or builder test, so a backfill never exports fabricated test content.
7. Confirm the token is gone from the remote (Security first). If not, flag it.

**Acceptance:** findings table, field-mapping table (db column → frontmatter/body), session classification, mechanism choice. **STOP.**

## PHASE O1: Design approval (Rizwan chooses)
Present the format above with any adjustments from O0. Get decisions on:
- **Folder name:** `Shadow_work/` (default).
- **Backfill:** export existing **real** sessions (listed in O0) or start from go-live only. Never export builder test sessions.
- **Sync frequency:** every 30 min (default). The repo still only updates on obsidian-git's 10-min cycle.
- **Deletions:** if a session is deleted in Hermes, should its note be deleted too? Default: yes. Warn that git history keeps old versions in the private repo.
- **Reference/ copies:** include them or not (default: include `instructions.md`, `runbook_selected.md`, `tool_shelf_sources.md`; never `runbook_full.md` or the source PDFs).
- **Optional `.base` view.**

**Acceptance:** an approved format and settings table. **STOP.**

## PHASE O2: Build
1. Write the export script, e.g. `~/.local/bin/shadow-vault-export`, in Python, stdlib only:
   - read-only on `state.db` and the knowledge folder
   - writes only under `<vault>/Shadow_work/`
   - **idempotent**: it rewrites a file only when the rendered content changed, so obsidian-git doesn't make churn commits
   - atomic writes (temp file + rename)
   - LF, UTF-8, Windows-safe filenames
   - skips active sessions
   - excludes cron, gate and retrospective-job sessions from `Sessions/` (reviews go to `Reviews/` instead)
   - applies the O1 decisions (backfill, deletions)
   - `--dry-run` prints the planned writes without writing
   - logs to `$P/logs/vault_export.log` with counts only, never content
2. Schedule it with the O0 mechanism, **paused**.
3. No change to SOUL.md, the skills, the toolsets or the models.

**Acceptance:** the script source, a `--dry-run` listing, and the job details (paused). **STOP.**

## PHASE O3: Test
Run the job by hand while it stays paused.
1. **First real run** (or a dry run if backfill = none):
   - Show the created tree, and one session note, the status note and `_Index.md` in full, so Rizwan can check them in Obsidian. Use a real session only if Rizwan approves showing it; otherwise use a short scripted test session that is deleted afterwards along with its note.
   - Confirm the notes render in Obsidian: properties panel, links, tags.
2. **Idempotency:** run it twice in a row. The second run must report 0 writes.
3. **Update:** continue a session, then re-run. Only that note changes.
4. **Deletion:** delete a test session in Hermes, then re-run. Its note follows the O1 deletion setting.
5. **Sync:** after the next obsidian-git cycle, confirm `Shadow_work/` appears in the GitHub repo. Check through the GitHub web UI or `gh` with no token printed.
6. **Leak scan** over `Shadow_work/`, all of which must return zero: no `.env` content, no `sk-`, `ghp_` or bot-token patterns, no SOUL.md header text, no tool-call JSON.
7. **Hygiene:** remove the test session(s) and their notes. Confirm no fabricated content remains in the vault.

> **Warning: git history.** Any test note that was pushed stays in git history. Run the tests **before** the next obsidian-git push where possible, using `--dry-run` or a temporary folder outside the vault. If a test note was pushed anyway, report it to Rizwan.

**Acceptance:** tree listing, sample notes, idempotency/update/deletion results, GitHub confirmation, leak scan output. **STOP.**

## PHASE O4: Go live and document
1. **On Rizwan's "go",** resume the export job and show the next run time in IST.
2. Append an **"Obsidian export (date)"** section to `/mnt/d/Hermes/BUILD_LOG.md` covering:
   - vault path, folder and format
   - mechanism, schedule and job id
   - the one-way rule
   - backfill and deletion decisions
   - the leak scan
   - deviations

   Add verification lines to §10, e.g. `shadow-vault-export --dry-run` and `tail $P/logs/vault_export.log`.
3. Add **"Obsidian"** to the cheat sheet:
   - where to look (`Shadow_work/_Index.md`)
   - that notes are generated, so don't edit them; link to them instead
   - how to force a sync (`shadow-vault-export`)
   - how to pause it
4. Show `git status` and the diff in `/mnt/d/Hermes`. **No commit without Rizwan's "go".**

**Acceptance:** live job status, docs diffs, final checklist O0–O3. **STOP. End of handover.**

---

## Out of scope
- Any vault → Hermes direction, or giving the agent tool access to the vault.
- Editing any vault file outside `Shadow_work/`, changing obsidian-git settings, or running git in the vault.
- Exporting `state.db`, `.env`, `SOUL.md` or the source PDFs into the vault.
- Changing models, toolsets, skills, Telegram or Discord.
