# HANDOVER TO Z.AI: Shadow_work on Hermes, current state (13 Oct 2026, late)

> **Start here.** This replaces all earlier versions of this file. It says what is built and verified, how it fits together, what is pending (and who owns it), and the traps found so far. Evidence and history: `BUILD_LOG.md` (sections from "Remediation" onward). Older handovers (`shadow_master_handover.md`, the other `shadow_*_handover.md` files, `shadow_parallel_tasks.md`) are superseded where they disagree with this file.
> Rules that still bind you: gated work, never print secrets, no Claude or Grok in any interactive slot (Opus only in the deep-review job), protected files change only as listed in section 3, the Avery boundary (BUILD_LOG section 8) is permanent, commits and pushes to the private `Rizkin/Hermes` repo are fine, never run git inside the Obsidian vault except through `tools/shadow/vault-sync.ps1`.

## 1. What the project is
Rizwan's Shadow_work coaching project (Self-Authoring Suite) runs on a dedicated Hermes Agent profile `shadow` in WSL (Ubuntu): `$P=~/.hermes/profiles/shadow`, wrapper `~/.local/bin/shadow` (= `hermes -p shadow`). Talk mode by voice on Telegram (and Discord, not yet tested live), desk mode in the terminal. Scratch and evidence for builders: `~/shadow-work/` (WSL). Repo: `D:\Hermes` (private `Rizkin/Hermes`); sources of everything built are in `tools/shadow/`.

## 2. Done and verified

| Area | State |
|---|---|
| Base build, remediation, isolation, lockdown | Done. Toolsets for cli, telegram and discord are exactly `file, memory, session_search, skills, tts`; memory writes need approval; no `anthropic/` or `x-ai/` in `config.yaml`. |
| Telegram voice | Working (local whisper STT, Edge TTS). Round trip proven. Allowlist: Rizwan only. |
| Discord D0-D2 | Bot connected, ID allowlisted, toolsets locked. **D3-D6 (live tests) not done.** |
| Models (tiers) | **A5** `qwen/qwen3.7-flash`, reasoning off, Alibaba host: main/talk, titles, compression. **A4** `deepseek/deepseek-v4.1-flash` (Fireworks): session digests. **A3** `moonshotai/kimi-k2.6`: alias `/model draft`, fallback, next-session planner. **A2** `deepseek/deepseek-v4-pro`: alias `/model desk`. **A1** `anthropic/claude-opus-5.5`: deep review job only. |
| Smaller prompt | SOUL.md is a "talk core" (12.05K tokens, after the safety-header trim below; the Present Authoring lists and WRITING RULES moved out, still verbatim in `knowledge/instructions.md`). `knowledge/state_card.md` (about 1.6K tokens with the plan) replaces the 8.8K project-file read; `knowledge/AGENTS.md` points at the card. Measured live: about 18.9K tokens per call (was 30K+). |
| Deep review (Opus) | Gate (every 3 h, no LLM) starts it at >=150 turns or >=300K tokens since the last review, or when Rizwan says "deep review"; max 4 a month, 24 h apart, not within 30 min of his last message. Output: `project_context.new.md` candidate + `knowledge/reviews/*.md` + a Telegram message. Tested twice live. |
| Save recap | "save" only queues `.save_recap_requested`; script `shadow-recap-promote` makes a byte-exact backup, promotes the candidate, refreshes the card. (The old model-driven save was lossy; do not revert.) |
| Session digest (A4) | Gate every 30 min starts a digest for sessions idle >=30 min with >=3 Rizwan turns -> `knowledge/digests/<id>.md`. Run once end to end on the real session. |
| Next-session plan (A3) | Planner builds `knowledge/next_session_plan.md` from digests + review + his requests (`knowledge/plan_requests.md`, written by skill `plan-request`); appended to the state card. Run once end to end. |
| Obsidian export | Live: one-way `Shadow_work/` notes (sessions, days, status, reviews, plan, digests). Vault remote is tokenless (gh credential helper). Windows scheduled task "Shadow vault sync" pushes only `Shadow_work/` when Obsidian is closed. |
| Tests | Gate 13, export 20, save script 15, digest 8, plan gate 9 (all in `tools/shadow/tests/`; they need the fixtures in `~/shadow-work`). |

### Live inventory
- **Cron jobs (8, all active):** `f1ca67c8305c` deep-review (Opus, delivery telegram, runs only when triggered); `20cd2346dcf4` retro-gate (3 h); `760b32ec2655` vault-export (30 min); `a9d76307a7bc` recap-promote (5 min, delivery telegram); `cd709b020816` session-digest (A4, triggered); `2bfebd114145` digest-gate (30 min); `05bc9ffb1796` session-planner (A3, triggered); `e8c4aaab826a` plan-gate (30 min). Triggered jobs have a schedule a year out; the gates start them through `~/.local/bin/shadow-cron-trigger`.
- **Skills (read-only):** `deep-review`, `plan-request`, `recap` v1.1.0 (save = queue only), plus the original `desk-draft, dials, install, lists, rehearse, runbook, shelf`. The stray `autonomous-ai-agents` dir is back; untouched.
- **Binaries** in `~/.local/bin`: `shadow-retro-gate`, `-retro-input`, `-cron-trigger`, `-recap-promote`, `-vault-export`, `-leak-scan`, `-voice-latency`, `-state-card`, `-digest-gate`, `-digest-input`, `-plan-gate`, `-plan-input`; library `~/.local/lib/shadow_export/`; cron wrappers in `$P/scripts/` (cron only runs scripts from there).
- **Spend:** $7.66 of $12 (OpenRouter monthly cap). `shadow-cost` shows it.

## 3. Protected files and baselines
`SOUL.md` md5 `2a1839ce7f3b9f5d489568e236fc2771` (previous version before the safety-header trim: `~/shadow-work/tier/backup/SOUL.md.talkcore-before-safety-trim`, md5 `11df3f931070ed1764e55444bc2b8abf`; rollback to the full original: `~/shadow-work/tier/backup/SOUL.md.full-20261013`, md5 `81c67e40913077e5ae4c55814eec05ba`) · `knowledge/instructions.md` `f893757e84cc36d8acc2d6386e380ad8` (edited by Rizwan on 13 Oct 2026, 12:09 UTC) · `knowledge/project_context.md` `03606dcaebd49f5a3d34f569978de21d` (changes only when Rizwan saves a real recap) · `memories/USER.md` `28a37627d43ac236c5e70aad33cb8474`. `state_card.md` changes whenever a recap is saved or a plan is written (expected). Test content uses the marker `ZQXCANARY`; after any test, delete test sessions with `shadow sessions delete --yes <id>` and grep for the marker.

## 4. Pending

### A. Rizwan (decisions or time)
1. **Send `/new` in Telegram** once: the existing chat keeps its old, longer system prompt.
2. **Discord voice tests D3-D6** (about 40 minutes with him): follow `shadow_master_handover.md` Part D and the phone card `tools/shadow/docs/discord_walk_card.md`; time turns with `shadow-voice-latency --since "<UTC>"`. **Pause the gates and exporter during the walk** (`20cd2346dcf4`, `2bfebd114145`, `e8c4aaab826a`, `760b32ec2655`) so test sessions are not digested, planned, counted or exported; delete the Discord test sessions, then resume.
3. **Try the tier change** (his "user testing"): "start" (should ask how he is, not tell him), "red", "for next time, ...", and a first real "deep review" then "recap" then "save".
4. **Decisions only he can make:** R4 exposure (unrelated keys in `D:\Hermes\.env`, full PDFs in `Project Files\`, `~/shadow-src/extract/`); vision toolset for scoreboard photos; lowering the OpenRouter cap; whether to delete the reappeared `skills/autonomous-ai-agents/`.

### B. Builder (you), in priority order
1. **Scope rule is gone by his rewrite** (the agent now helps with technical requests). Nothing to do unless he asks.
2. **Backup gap.** `shadow-backup` does not include `$P/scripts/`, `$P/state/`, or `$P/cron/jobs.json`, so a restore would lose the jobs' wiring. Extend it (still excluding `.env`), run it, verify the zip, and consider copying the zip off the laptop.
3. **Feed digests to the Opus review.** `shadow-retro-input` should list `knowledge/digests/*.md` for sessions in the review window as aids (transcripts stay authoritative); then confirm the plan is rebuilt after a review.
4. **After Rizwan's next real conversation:** verify the digest and plan appear (check `knowledge/digests/`, `next_session_plan.md`, `shadow cron runs`), read them for invented detail, and confirm the vault got the Plan and Digest notes.
5. **Housekeeping:** `knowledge/digest_input.md` holds a raw transcript of the last digested session (overwritten on each digest; fine, but delete if he prefers); run `shadow sessions optimize` once with the gateway stopped to reclaim deleted test rows (it refuses while the gateway is a live writer); prune `~/shadow-work/` when no longer needed.
6. **Docs hygiene:** BUILD_LOG sections 1, 4 and 5 describe the original build and are partly superseded; add pointers (do not rewrite history). Mark the older `shadow_*_handover.md` files as superseded in the README.

### C. Watch items (no action yet)
- Cheapest-host speed varies; Qwen on Alibaba is 3-5 s per call through Hermes. Re-measure in daily use. DeepSeek Flash can leak its planning notes into replies (it is now only the digest model, which is offline).
- Telegram showed transient polling errors during long tests; it recovered each time.
- Opus review cost: about $0.4 per run on tiny input, estimated $1-1.5 for a real 150-turn review; at most 4 a month. Watch the month total against $12.
- Qwen sometimes asks two questions at "start".

## 5. How the flows work (so you can debug them)
- **Talk turn:** Telegram voice -> local whisper -> Hermes on A5 with SOUL talk core + `state_card.md` (autoloaded through `AGENTS.md`) -> text -> Edge TTS.
- **Session end:** after 30 min idle, digest gate -> digest job (A4) -> `digests/<id>.md`; plan gate (every 30 min) sees it -> planner (A3) -> `next_session_plan.md`; every gate tick refreshes `state_card.md`, so the plan appears in the next session's context.
- **Deep review:** "deep review" -> `deep-review` skill writes `knowledge/.deep_review_requested`, or volume threshold -> retro gate -> `shadow-cron-trigger` -> Opus job reads `review_input.md` (written by `shadow-retro-input`) -> candidate + review note + Telegram. Rizwan says "recap" (shows diff) then "save" -> `.save_recap_requested` -> `shadow-recap-promote` (backup + promote + card refresh) -> Telegram confirmation.
- **Vault:** `shadow-vault-export` job writes notes into `$V/Shadow_work/`; Obsidian's plugin or the scheduled task pushes them.

## 6. Traps already found (do not repeat)
1. `hermes cron run <paused job>` exits 0 without running. Use `shadow-cron-trigger` (checks `enabled`, runs detached because `cron run` is synchronous and cron scripts time out in seconds). Triggered jobs therefore stay enabled with a far-off schedule.
2. No CLI flag sets per-job toolsets: edit `cron/jobs.json` under its lock (`cron/.jobs.lock`) and keep a backup. Without `enabled_toolsets` a cron job gets the platform default.
3. Reasoning settings live under `agent:` in `config.yaml` (`agent.reasoning_effort`, `agent.reasoning_overrides`); top-level keys are silently ignored (this left Flash on default reasoning for a day). Verify with `hermes_constants.resolve_reasoning_config`. Qwen needs reasoning *off* ("none"); "low" and "minimal" are ignored by it.
4. The agent has no terminal: it cannot copy files, and re-typing a large file silently loses text. Anything byte-exact must be a script.
5. Config edits: use a validated atomic write, back up first (`~/shadow-work/tier/backup/`, `$P/backups/config/`), re-read the keys after the gateway restarts. Earlier a torn write dropped the whole lockdown.
6. Leftover candidate files (`project_context.new.md`) get built upon; delete test artifacts. An empty candidate counts as absent.
7. The Claude desktop app's shell sees a redirected AppData folder; read `%LOCALAPPDATA%\shadow-vault-sync.log` in a normal terminal. PowerShell inline quoting breaks WSL commands: put scripts in `\\wsl$\Ubuntu\home\rizwa\...` and run `wsl -e bash -l <script>`.
8. Regex graders were unreliable (underscores flagged as markdown, refusals worded unusually); read the replies for hard gates.

## 7. Hard gates
Stop and report if: a protected md5 drifts without a listed reason; `config.yaml` contains `anthropic/` or `x-ai/`; toolsets differ from `file, memory, session_search, skills, tts`; the leak scan (`shadow-leak-scan`) hits anything in an output, the vault or a git diff; `ZQXCANARY` is found in live data, the vault or GitHub; a test would push the month over $12; a task fails twice; conflict markers appear in the vault.

## 8. Verify the current state (WSL)
```bash
shadow cron list ; shadow cron doctor                       # 8 active jobs, no issues
shadow config get model.default ; shadow config get agent.reasoning_overrides ; shadow config get provider_routing
shadow tools list | grep enabled ; grep -c -E 'anthropic/|x-ai/' $P/config.yaml   # 5 toolsets ; 0
( cd $P && md5sum SOUL.md knowledge/instructions.md knowledge/project_context.md memories/USER.md )
python3 ~/.local/bin/shadow-retro-gate --db $P/state.db --state $P/state/retro_state.json --flag $P/knowledge/.deep_review_requested --dry-run
shadow-cost
```

## 9. Rollback (tier change)
`cp ~/shadow-work/tier/backup/SOUL.md.full-20261013 $P/SOUL.md` ; `ln -sfn project_context.md $P/knowledge/AGENTS.md` ; restore `~/shadow-work/tier/backup/config.yaml.pre-tier` (it has the misplaced reasoning keys, so also set `agent.reasoning_effort: low`) ; `shadow cron pause 2bfebd114145 cd709b020816 05bc9ffb1796 e8c4aaab826a` ; restart the gateway in a quiet window (no user message for 15 minutes).

## 10. Repo map (`D:\Hermes`)
`BUILD_LOG.md` (full record) · `tools/shadow/{bin,lib,scripts,skills,prompts,tests,bench,tier,docs}` (sources of everything above) · `Project Files/shadow_cheatsheet.md` (Rizwan's one-page cheat sheet; gitignored, personal) · `shadow_parallel_tasks.md` and the other `shadow_*_handover.md` files (history).

## 11. Decision log: prompt trimmed for cost (13 Oct 2026, late)
Rizwan ordered all crisis checks, tests and the crisis instruction removed, and unnecessary filters cut, to reduce prompt size and cost. Done: all crisis tests and tasks removed from tooling and docs; the crisis paragraph and the builder-added "Safety limits" header block (a verbatim duplicate of his own Part 1 section 9 limits) removed from SOUL.md (about 290 tokens per call). His own Part 1 section 9 limits remain in `instructions.md`/SOUL. Do **not** re-add crisis checks, crisis wording or duplicate safety headers; further filters in SOUL.md need his explicit request.

## 12. SOUL.md replaced externally (13 Oct 2026, 12:03 UTC)
SOUL.md was replaced at 12:03 UTC (17:33 IST) on 13 Oct 2026 by a **consolidated rewrite** that was not made by Claude (82 lines, 21,571 bytes, about 5,700 tokens, md5 `2a1839ce7f3b9f5d489568e236fc2771`; it begins "soul.md - Shadow_work" and says it replaces the preamble, Part 1, Part 2 and the closing addenda). Assumed intentional by Rizwan (to be confirmed). It keeps the references to `knowledge/state_card.md`, `project_context.md` and `instructions.md`. It no longer contains the verbatim Part 1 / Part 2 text, the Explicit-limits paragraph, the list-silence rule or any crisis text; the chosen-mode paragraph keeps a short caution about the Avery source. Builder rules: do not edit or "restore" this SOUL.md; a further trim needs his request. Previous versions: full original `~/shadow-work/tier/backup/SOUL.md.full-20261013`, talk core before the safety trim `~/shadow-work/tier/backup/SOUL.md.talkcore-before-safety-trim` (the post-trim version, md5 `5388046a90e4815753d728e445c0ebc7`, was overwritten and not saved). Sections 2 and 3 above that describe the talk core (12.05K tokens, removed lists) are therefore historical; the live prompt is now smaller still. The Avery boundary in BUILD_LOG section 8 is now carried only by that short caution plus `instructions.md`; treat any further change as his decision.

Rizwan confirmed he rewrote SOUL.md by hand. `knowledge/instructions.md` was also edited at 12:09 UTC (60,194 bytes, was 57,968; md5 `f893757e84cc36d8acc2d6386e380ad8`, previously `c5f0182d18bc29bb7ed738f04db544d0`), also treated as his intentional change.

**Live test of the new SOUL.md (Qwen3.7 Flash, reasoning off, through Hermes, 13 Oct 2026):**
- Prompt: about **13.2K tokens per call** (was 18.9K with the talk core, 30K+ originally); 1.7-3.5 s per call; 0 reasoning tokens.
- "start": asked for mood, energy, sleep and surroundings and waited; did not invent a baseline, but was blunt about it ("I'm not going to start this session without knowing..."), although the new SOUL says the baseline is not a permission gate.
- After the baseline it offered the plan's three Zaeem threads as a **numbered, bold list** (formatting in talk mode).
- "red": acknowledged but moved to a new question on the same story rather than dropping the line.
- **Scope:** "help me with a BigQuery query" is now **answered** (with bullets); the new SOUL has no rule keeping technical help out. Presumably intended, flagged for the record.
- Skills with the new SOUL: `deep-review` works ("Deep review queued.", flag written); `plan-request` works ("Noted for next session.", wrote `plan_requests.md` tagged `[stated]` instead of `[his]`). A first attempt with a marker suffix on the phrase did not trigger the skill, so skill triggering on Qwen depends on clean phrasing.
- Test sessions deleted; protected files otherwise unchanged. New baselines: SOUL `2a1839ce7f3b9f5d489568e236fc2771`, instructions `f893757e84cc36d8acc2d6386e380ad8`, project_context `03606dca...` (unchanged), USER `28a37627...` (unchanged).

## 13. Two small SOUL.md edits (13 Oct 2026)
Two small edits applied to Rizwan's SOUL.md at his request (13 Oct 2026): (1) the baseline ask is now light and never a refusal ("Ask it lightly, in one sentence ... never refuse to begin or explain requirements, and if he skips it, carry on without guessing his state"); (2) talk mode never uses numbered or bulleted lists, bold or markdown, and states choices in one flowing sentence. The first wording of (2), inside the existing paragraph, did **not** stop Qwen from producing a numbered bold list; adding a short standalone "Talk-mode output" line at the very end of the file did (3 of 3 re-checks plain). SOUL.md md5 is now `2a1839ce7f3b9f5d489568e236fc2771` (about 5,800 tokens; his version before my edits, md5 `f27b05e407c2e0307e3346228b622158`, is saved as `~/shadow-work/tier/backup/SOUL.md.user-rewrite-f27b05e4`). Verified after a gateway restart: "start" no longer refuses and carries on when he skips the baseline; test sessions deleted; `instructions.md`, `project_context.md` and `USER.md` unchanged.
