> **SUPERSEDED (14 Oct 2026):** see `shadow_zai_handover_14oct.md` for the current Z.ai handover.

# HANDOVER TO Z.AI: Shadow_work on Hermes, current state (13 Oct 2026, evening)

> **Start here.** This replaces every earlier version of this file. It covers: what the project is, what is built and verified, the exact live inventory, what is pending and who owns each item, how the flows work, traps already found, hard gates, verification commands and rollback. History and evidence live in `BUILD_LOG.md` (sections from "Remediation" onward). The other `shadow_*_handover.md` files and `shadow_parallel_tasks.md` are history and are superseded wherever they disagree with this file.
>
> **Rules that bind you:** work in gated steps; never print secrets; no Claude or Grok in any interactive slot (Opus only in the deep-review job); **do not edit or "restore" Rizwan's `SOUL.md` or `knowledge/instructions.md`** (he rewrote both by hand on 13 Oct; further changes only at his request); commits and pushes to the private `Rizkin/Hermes` repo are fine; never run git inside the Obsidian vault except through `tools/shadow/vault-sync.ps1`; do not re-add crisis checks, crisis wording or duplicate safety headers (his decision, section 4D).

## 1. The project in one paragraph
Rizwan's Shadow_work coaching project (the Self-Authoring Suite) runs on a dedicated Hermes Agent profile `shadow` in WSL Ubuntu: `$P=~/.hermes/profiles/shadow`, wrapper `~/.local/bin/shadow` (= `hermes -p shadow`). Talk mode is by voice on Telegram (Discord is connected but untested live); desk mode is in the terminal. Cheap models do the talking, a chain of offline jobs digests each session and drafts a plan for the next one, and Claude Opus runs only for rare deep reviews. Notes are mirrored one-way into his Obsidian vault. Scratch and evidence: `~/shadow-work/` (WSL). Repo: `D:\Hermes` (private `Rizkin/Hermes`); sources of everything built are under `tools/shadow/`.

## 2. Done and verified

| Area | State |
|---|---|
| Build, remediation, isolation, lockdown | Done. Toolsets for cli, telegram and discord are exactly `file, memory, session_search, skills, tts`; memory writes need approval; no `anthropic/` or `x-ai/` in `config.yaml`. |
| Telegram voice | Working: local whisper STT, Edge TTS, allowlist is Rizwan only. |
| Discord | D0-D2 done (bot connected, ID allowlisted, toolsets locked). **D3-D6 live tests not done.** |
| Model tiers | **A5** `qwen/qwen3.7-flash`, reasoning off, Alibaba host: main/talk, titles, compression. **A4** `deepseek/deepseek-v4.1-flash` (Fireworks): session digests. **A3** `moonshotai/kimi-k2.6`: alias `/model draft`, automatic fallback, next-session planner. **A2** `deepseek/deepseek-v4-pro`: alias `/model desk`. **A1** `anthropic/claude-opus-5.5`: deep-review job only. |
| Prompt size | SOUL.md is Rizwan's own consolidated rewrite (about 5,800 tokens; he replaced my 12K talk core at 12:03 UTC). `knowledge/state_card.md` (about 1.6K tokens with the plan) is auto-loaded through `knowledge/AGENTS.md` instead of the 8.8K project file. Measured live before his latest small edits: about **13.2K tokens per call** (was 30K+ originally), 1.7-3.5 s per call, 0 reasoning tokens. |
| SOUL.md edits (13 Oct) | I applied two small edits at his request: a lighter baseline ask that never refuses to begin, and "no lists, bold or markdown in talk mode; state choices in one flowing sentence" as a standalone last line (placing it mid-paragraph did not work on Qwen). Verified. |
| Deep review (Opus) | Gate (every 3 h, no LLM) starts it at >=150 Rizwan turns or >=300K tokens since the last review, or when he says "deep review"; max 4 a month, 24 h apart, not within 30 min of his last message. Output: `project_context.new.md` candidate + `knowledge/reviews/*.md` + a Telegram message. Tested twice live; the "deep review" phrase works on the current SOUL. |
| Save recap | "save" only queues `.save_recap_requested`; `shadow-recap-promote` makes a byte-exact backup, promotes the candidate and refreshes the state card. The old model-driven save was lossy; do not revert it. |
| Session digest (A4) | Every 30 min a gate starts a digest for sessions idle >=30 min with >=3 Rizwan turns, writing `knowledge/digests/<id>.md`. Run once end to end on his real session. |
| Next-session plan (A3) | The planner builds `knowledge/next_session_plan.md` from digests + latest review + his requests; it is appended to the state card so the agent sees it at "start". His own requests come from skill `plan-request` ("for next time...") into `knowledge/plan_requests.md` and always come first. Run once end to end; the skill works with clean phrasing. |
| Obsidian export | Live and one-way: `Shadow_work/` notes (sessions, days, status, reviews, plan, digests). Vault remote is tokenless (gh credential helper). Windows scheduled task "Shadow vault sync" pushes only `Shadow_work/` when Obsidian is closed. |
| Tests | Gate 13, export 20, save script 15, digest 8, plan gate 9 (in `tools/shadow/tests/`; they need the fixtures in `~/shadow-work`). |

### Live inventory
- **Cron jobs (8, all active):** `f1ca67c8305c` shadow-deep-review (Opus; delivery telegram:2046451722; runs only when triggered) · `20cd2346dcf4` shadow-retro-gate (3 h) · `760b32ec2655` shadow-vault-export (30 min) · `a9d76307a7bc` shadow-recap-promote (5 min; delivery telegram) · `cd709b020816` shadow-session-digest (A4; triggered) · `2bfebd114145` shadow-digest-gate (30 min) · `05bc9ffb1796` shadow-session-planner (A3; triggered) · `e8c4aaab826a` shadow-plan-gate (30 min). The "triggered" jobs have a schedule a year out; the gates start them through `~/.local/bin/shadow-cron-trigger`. Per-job toolsets are set in `cron/jobs.json` (deep review `file, session_search, skills`; digest and planner `file`).
- **Skills (read-only):** `deep-review`, `plan-request`, `recap` v1.1.0, plus the originals `desk-draft, dials, install, lists, rehearse, runbook, shelf`. The stray `autonomous-ai-agents` dir has reappeared (untouched).
- **Binaries** in `~/.local/bin`: `shadow-retro-gate`, `-retro-input`, `-cron-trigger`, `-recap-promote`, `-vault-export`, `-leak-scan`, `-voice-latency`, `-state-card`, `-digest-gate`, `-digest-input`, `-plan-gate`, `-plan-input`. Library `~/.local/lib/shadow_export/` (`render.py`, `writer.py`, `retro_lib.py`). Cron wrappers live in `$P/scripts/` (cron only runs scripts from there).
- **Knowledge folder:** `instructions.md`, `project_context.md`, `state_card.md`, `AGENTS.md` (-> `state_card.md`), `next_session_plan.md`, `digests/`, `runbook_selected.md`, `runbook_full.md`, `tool_shelf_sources.md`, plus a leftover `digest_input.md` (raw transcript of the last digested session).
- **Spend:** $7.67 of the $12 OpenRouter monthly cap (`shadow-cost`).

## 3. Protected files and baselines (13 Oct 2026, evening)
| File | md5 | Rule |
|---|---|---|
| `SOUL.md` | `2a1839ce7f3b9f5d489568e236fc2771` | Rizwan's file; his version before my two edits is `~/shadow-work/tier/backup/SOUL.md.user-rewrite-f27b05e4` (md5 `f27b05e4...`). Older: `SOUL.md.full-20261013` (original, md5 `81c67e40...`), `SOUL.md.talkcore-before-safety-trim`. Do not edit without his request. |
| `knowledge/instructions.md` | `f893757e84cc36d8acc2d6386e380ad8` | He edited it at 12:09 UTC (60,194 bytes; was 57,968, md5 `c5f0182d...`). Do not edit. |
| `knowledge/project_context.md` | `03606dcaebd49f5a3d34f569978de21d` | Changes only when he saves a real recap. |
| `memories/USER.md` | `28a37627d43ac236c5e70aad33cb8474` | Two `[stated]` entries only. |
| `knowledge/state_card.md` | varies | Rebuilt by every gate tick, every plan and every saved recap; expected to change. |

Test content uses the marker `ZQXCANARY`. After any test, delete test sessions with `shadow sessions delete --yes <id>` (never the real Telegram session `20261013_021015_33b8499a`; cron-run sessions are harmless) and grep for the marker.

## 4. Pending

### A. Rizwan (decisions or time)
1. **Send `/new` in Telegram** so the chat uses the current, shorter SOUL.md and state card.
2. **Discord voice tests D3-D6** (about 40 minutes with him): `shadow_master_handover.md` Part D plus the phone card `tools/shadow/docs/discord_walk_card.md`; time turns with `shadow-voice-latency --since "<UTC>"`. **Pause the gates and exporter during the walk** (`20cd2346dcf4`, `2bfebd114145`, `e8c4aaab826a`, `760b32ec2655`) so test sessions are not digested, planned, counted or exported; delete the Discord test sessions, then resume them.
3. **Try the system in real use:** "start", a "red" (see C2), "for next time, ...", and a first real "deep review" then "recap" (shows a diff) then "save". These flows have only been exercised in scripted tests.
4. **Decisions only he can make:** R4 exposure (unrelated keys in `D:\Hermes\.env`, full PDFs in `Project Files\`, `~/shadow-src/extract/`); vision toolset for scoreboard photos; lowering the OpenRouter cap; whether to delete the reappeared `skills/autonomous-ai-agents/`.

### B. Builder (you), in priority order
1. **Planner tag mismatch (small bug).** The planner prompt (job `05bc9ffb1796`, source `tools/shadow/prompts/plan_prompt.md`) copies lines "marked [his]", but with the current SOUL the agent writes `plan-request` lines tagged `[stated]`. Make the planner treat `[his]` and `[stated]` alike (edit the job prompt via `shadow cron edit`, update the repo copy, and keep the skill text consistent).
2. **Backup gap.** `shadow-backup` omits `$P/scripts/`, `$P/state/` and `$P/cron/jobs.json`, so a restore would lose the jobs' wiring; it should also include the new `knowledge/digests/`, `plan_requests.md` and the SOUL backups. Extend it (still excluding `.env`), run it, verify the zip, and consider copying the zip off the laptop (the Obsidian vault only holds the notes).
3. **Feed digests to the Opus review.** `shadow-retro-input` should list `knowledge/digests/*.md` for sessions in the review window as aids (transcripts stay authoritative); confirm the plan is rebuilt after a review.
4. **After Rizwan's next real conversation:** verify a digest and a plan appear (`knowledge/digests/`, `next_session_plan.md`, `shadow cron runs`), read them for invented detail, and confirm the vault received the `Plan/` and `Digests/` notes.
5. **Skill-trigger robustness.** The new SOUL no longer mentions skills; `deep-review` and `plan-request` triggered on Qwen, but one attempt with an odd suffix on the phrase did not. Watch triggers over real use; if a skill misses, propose to Rizwan a one-line pointer in SOUL.md (his file).
6. **Housekeeping:** `knowledge/digest_input.md` is a raw transcript (overwritten per digest; delete if he prefers); run `shadow sessions optimize` once with the gateway stopped to reclaim deleted test rows (it refuses while the gateway is a live writer); prune `~/shadow-work/` when no longer needed.
7. **Docs hygiene:** BUILD_LOG sections 1, 4 and 5 describe the original build and are partly superseded: add pointers, do not rewrite history. Mark the older `shadow_*_handover.md` files as superseded in the README.

### C. Watch items (no action unless he asks)
1. **Speed and cost:** Qwen on Alibaba is 1.7-3.5 s per call through Hermes; cheapest-host speed can vary. Opus review: about $0.4 per run on tiny input, estimated $1-1.5 for a real 150-turn review, at most 4 a month; watch the month total against $12.
2. **"red" handling:** in a test, "red" was acknowledged but the agent moved to a new question on the same story instead of dropping the line. Observe in real use; any fix is a change to his SOUL.md.
3. **Format in options:** one reply used line breaks between choices (plain sentences, no numbering). Acceptable; recheck in voice.
4. **Telegram polling:** transient errors during long tests; it recovered by itself each time.

### D. Decisions already made (do not reopen)
- No crisis tests, benchmark prompts, graders or instruction text. The crisis paragraph and the duplicate "Safety limits" header are gone from SOUL.md (his explicit order, for prompt size and cost). His own Part 1 section 9 limits remain only inside `instructions.md`; the current SOUL carries just a short caution about the Avery source in its "chosen mode" paragraph. Treat any change as his decision.
- The technical-help scope rule is gone: the agent now answers requests like a BigQuery query. Intended.
- Cheapest-host policy for model routing, any data policy (his earlier decision); Claude only for deep reviews.
- Obsidian: backfill real sessions, delete a note when its session is deleted, no Reference folder, no `.base` view.

## 5. How the flows work (for debugging)
- **Talk turn:** Telegram voice -> local whisper -> Hermes on A5 with SOUL.md + `state_card.md` (auto-loaded via `AGENTS.md`) -> text -> Edge TTS.
- **Session end:** after 30 min idle the digest gate starts the digest job (A4) -> `digests/<id>.md`; the plan gate (every 30 min) sees it -> planner (A3) -> `next_session_plan.md`; every gate tick rebuilds `state_card.md`, so the plan shows up in the next session's context.
- **Deep review:** "deep review" -> skill writes `knowledge/.deep_review_requested` (or the volume threshold is reached) -> retro gate -> `shadow-cron-trigger` -> Opus job reads `review_input.md` (from `shadow-retro-input`) -> candidate + review note + Telegram message. He says "recap" (diff shown), then "save" -> `.save_recap_requested` -> `shadow-recap-promote` (backup + promote + card refresh) -> Telegram confirmation.
- **Vault:** the export job writes notes into `/mnt/c/Users/rizwa/Documents/ObsidianVault/Shadow_work/`; Obsidian's plugin or the scheduled task pushes them.

## 6. Traps already found (do not repeat)
1. `hermes cron run <paused job>` exits 0 without running. Use `shadow-cron-trigger` (checks `enabled`, launches detached because `cron run` is synchronous and cron scripts time out in seconds). Triggered jobs therefore stay enabled with a far-off schedule.
2. No CLI flag sets per-job toolsets: edit `cron/jobs.json` under its lock (`cron/.jobs.lock`) with a backup. Without `enabled_toolsets` a cron job gets the platform default.
3. Reasoning settings live under `agent:` in `config.yaml` (`agent.reasoning_effort`, `agent.reasoning_overrides`); top-level keys are silently ignored. Qwen needs reasoning *off* ("none"); "low" and "minimal" are ignored by it. Verify with `hermes_constants.resolve_reasoning_config`.
4. The agent has no terminal: it cannot copy files, and re-typing a large file silently loses text. Anything byte-exact must be a script.
5. Config edits: validated atomic write, back up first (`~/shadow-work/tier/backup/`, `$P/backups/config/`), re-read the keys after the gateway restarts (a torn write once dropped the whole lockdown).
6. Leftover candidate files (`project_context.new.md`) get built upon: delete test artifacts. An empty candidate counts as absent.
7. A rule buried in the middle of a SOUL paragraph is often ignored by Qwen; a short standalone line at the end of the file works.
8. The Claude desktop app's shell sees a redirected AppData folder; read `%LOCALAPPDATA%\shadow-vault-sync.log` in a normal terminal. PowerShell inline quoting breaks WSL commands: put scripts in `\\wsl$\Ubuntu\home\rizwa\...` and run `wsl -e bash -l <script>`; inside such scripts avoid escaped `\$` in unquoted heredocs.
9. Regex graders were unreliable (underscores flagged as markdown, refusals worded unusually): read replies when judging behaviour. `shadow` run bare starts an interactive session; always use `shadow chat -Q --oneshot -q ...`.
10. The user edits files by hand (SOUL.md, instructions.md). Before changing anything, check its md5 against section 3 and ask if it differs.

## 7. Hard gates
Stop and report if: a protected md5 differs from section 3 without Rizwan having said so; `config.yaml` contains `anthropic/` or `x-ai/`; toolsets differ from `file, memory, session_search, skills, tts`; `shadow-leak-scan` hits anything in an output, the vault or a git diff; `ZQXCANARY` appears in live data, the vault or GitHub; a test would push the month over $12; a task fails twice; conflict markers appear in the vault.

## 8. Verify the current state (WSL)
```bash
P=~/.hermes/profiles/shadow
shadow cron list ; shadow cron doctor                       # 8 active jobs, no issues
shadow config get model.default ; shadow config get agent.reasoning_overrides ; shadow config get provider_routing
shadow tools list | grep enabled ; grep -c -E 'anthropic/|x-ai/' $P/config.yaml   # 5 toolsets ; 0
( cd $P && md5sum SOUL.md knowledge/instructions.md knowledge/project_context.md memories/USER.md )
python3 ~/.local/bin/shadow-retro-gate --db $P/state.db --state $P/state/retro_state.json --flag $P/knowledge/.deep_review_requested --dry-run
shadow-cost
```

## 9. Rollback
- **SOUL.md:** copy the wanted backup from `~/shadow-work/tier/backup/` over `$P/SOUL.md` (only with Rizwan's agreement), then restart the gateway in a quiet window (no user message for 15 minutes) and send `/new` in Telegram.
- **Tier change (models, card, digests, planner):** `ln -sfn project_context.md $P/knowledge/AGENTS.md`; restore `~/shadow-work/tier/backup/config.yaml.pre-tier` (it has the misplaced reasoning keys, so also set `agent.reasoning_effort: low`); `shadow cron pause 2bfebd114145 cd709b020816 05bc9ffb1796 e8c4aaab826a`; restart the gateway.

## 10. Repo map (`D:\Hermes`)
`BUILD_LOG.md` (full record, newest at the bottom) · `tools/shadow/{bin,lib,scripts,skills,prompts,tests,bench,tier,docs}` (sources of everything above; the live copies are in `~/.local/bin`, `~/.local/lib/shadow_export` and `$P/scripts`, keep them in sync) · `Project Files/shadow_cheatsheet.md` (Rizwan's one-page cheat sheet; gitignored, personal) · `shadow_parallel_tasks.md`, `shadow_master_handover.md` and the other `shadow_*_handover.md` files (history).

Paths: SOUL.md is `/home/rizwa/.hermes/profiles/shadow/SOUL.md` (Windows: `\\wsl$\Ubuntu\home\rizwa\.hermes\profiles\shadow\SOUL.md`).
