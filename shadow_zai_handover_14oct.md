# HANDOVER TO Z.AI: Shadow_work on Hermes, done and pending (14 Oct 2026)

> **Start here.** This is the Z.ai handover for the current state. It replaces `shadow_zai_handover_status.md`, which is superseded. `shadow_claude_code_handover.md` is the parallel handover for Claude Code and is kept in sync; where they disagree, check the live system (section 7) and then this file. `BUILD_LOG.md` (newest sections at the bottom) is the full evidence history.
>
> **Binding rules:**
> 1. Work in gated steps and stop for Rizwan's go before anything that changes live behaviour.
> 2. Never print secrets (`.env`, tokens, keys). Redact with `sed 's/=.*/=<x>/'`.
> 3. Do not edit or "restore" Rizwan's own files: `SOUL.md` and `knowledge/instructions.md` (he rewrote/edited them by hand). Check md5s (section 3) before touching anything nearby.
> 4. No Claude or Grok in any interactive slot. Opus runs only in the deep-review job.
> 5. Do not re-add crisis checks, crisis wording or duplicate safety headers (his decision).
> 6. Config changes only through `shadow config set` / `shadow tools` / `shadow cron edit`, with a backup first. Re-read every key after a gateway restart.
> 7. Never run git inside the Obsidian vault except through `tools/shadow/vault-sync.ps1`.
> 8. Commits to the private `Rizkin/Hermes` repo are allowed; keep commit messages short.

## 1. What the project is
Rizwan's Shadow_work coaching project (Self-Authoring Suite) runs on a dedicated Hermes profile `shadow` in WSL Ubuntu. `$P=~/.hermes/profiles/shadow`; wrapper `~/.local/bin/shadow` (= `hermes -p shadow`). Interfaces: Telegram (text-only since 14 Oct, same agent), Discord (voice channel for hands-free talk, text channel for typed use), and desk mode in the terminal. Scratch and evidence: `~/shadow-work/` (WSL). Repo: `D:\Hermes` (private `Rizkin/Hermes`); sources of everything built are under `tools/shadow/`.

## 2. Done and verified

| Area | State |
|---|---|
| Build, remediation, isolation, lockdown | Done. Toolsets for cli, telegram and discord are exactly `file, memory, session_search, skills, tts`. Memory writes need approval. No `anthropic/` or `x-ai/` in `config.yaml`. |
| Telegram | Text chat with the same agent. **Voice replies off** (`telegram:2046451722: off`, set by Rizwan with `/voice off`). Voice notes he sends are still transcribed locally. Allowlist: Rizwan only. |
| Discord | D0–D6 complete: bot connected, Rizwan allowlisted, V1–V8 done with Sonia UK voice, STT and stop-word hints verified. Voice replies on. The 10-minute outdoor walk is still open (Rizwan's time). |
| Speech-to-text | `stt.local.model: large-v3-turbo` with an `initial_prompt` vocabulary bias (stop words, Zaeem, EU4, bluntness, Socratic, recap, names). `stt.local.unload_after_idle_seconds: 300` (set 14 Oct): Whisper frees GPU memory after 5 idle minutes. The unload itself is not yet observed (needs a voice message plus 6 minutes of silence, then `nvidia-smi`). |
| TTS | `en-GB-SoniaNeural`, Rizwan's final choice. Do not change without his request. A NeuTTS voice clone was built and parked (72–84 s per reply on CPU, unusable live). |
| Model tiers | **A5** `qwen/qwen3.7-flash`, reasoning off (`agent.reasoning_overrides: qwen/qwen3.7-flash: none`), Alibaba host: main/talk, titles, compression. **A4** `deepseek/deepseek-v4.1-flash`: session digests. **A3** `moonshotai/kimi-k2.6`: next-session planner, `/model draft`, automatic fallback. **A2** `deepseek/deepseek-v4-pro`: `/model desk`. **A1** `anthropic/claude-opus-5.5`: deep-review job only. |
| Local models | Checked 14 Oct. Ollama models on the laptop (qwen3.5 0.8b/2b/9b, Ling-3.0-tiny) are too weak on Rizwan's prompt; none replaces A5. Not adopted. |
| SOUL.md | Rizwan's own consolidated rewrite (about 5,800 tokens). Two small edits applied at his request on 13 Oct: lighter baseline ask (never refuses to begin), and a standalone final line banning lists and markdown in talk mode. Verified live. |
| Prompt size | Live prompt about 13 K tokens per call (was 30 K+). `knowledge/state_card.md` (about 1.6 K tokens) is loaded through `knowledge/AGENTS.md` instead of the 8.8 K project file. |
| Deep review (A1) | Gate runs every 3 h (no model); starts Opus at 150 user turns or 300 K tokens since the last review, or when Rizwan says "deep review". Max 4 a month, 24 h apart. Output: candidate, review note, Telegram message. Tested twice live. |
| Save recap | "save" only queues `.save_recap_requested`; `shadow-recap-promote` makes a byte-exact backup, promotes the candidate and refreshes the state card. Do not revert to a model-driven save: it was lossy. |
| Session digest (A4) and next-session plan (A3) | Gates every 30 min start the digest job and then the planner for idle sessions. Two digests exist (`knowledge/digests/`). The plan exists (`knowledge/next_session_plan.md`). Tested with real data; not yet proven on a long unscripted conversation. |
| Obsidian export | Live and one-way into `Shadow_work/` (Sessions, Days, Status, Reviews, Plan, Digests). Remote is tokenless (gh credential helper). Windows task "Shadow vault sync" pushes when Obsidian is closed. |
| Backups | `shadow-backup` covers knowledge (incl. digests), skills, memories, sessions, plans, `scripts/`, `state/`, `cron/jobs.json`, state.db, SOUL.md, configs and the SOUL backups in `~/shadow-work/tier/backup/`. Excludes `.env`. |
| Tests | Gate 13, export 20, save script 15, digest 8, plan gate 9 (`tools/shadow/tests/`; they need fixtures in `~/shadow-work`). |

## 3. Live inventory and protected files (verified 14 Oct, evening)

**Cron jobs (8, all active):** `f1ca67c8305c` shadow-deep-review (Opus; delivers to Telegram; year-out schedule, trigger-only) · `20cd2346dcf4` shadow-retro-gate (3 h) · `760b32ec2655` shadow-vault-export (30 min) · `a9d76307a7bc` shadow-recap-promote (5 min; delivers to Telegram) · `cd709b020816` shadow-session-digest (A4, triggered) · `2bfebd114145` shadow-digest-gate (30 min) · `05bc9ffb1796` shadow-session-planner (A3, triggered) · `e8c4aaab826a` shadow-plan-gate (30 min). Gates start triggered jobs with `~/.local/bin/shadow-cron-trigger`.

**Skills:** `deep-review`, `plan-request`, `recap` v1.1.0, and the originals `desk-draft, dials, install, lists, rehearse, runbook, shelf`. The empty husk `skills/autonomous-ai-agents/` reappeared; deletion is Rizwan's call.

**Knowledge folder:** `instructions.md`, `project_context.md`, `state_card.md`, `AGENTS.md` (→ state_card), `next_session_plan.md`, `digests/`, `reviews/` (from the earlier deep-review test), `runbook_selected.md`, `runbook_full.md` (out of scope), `tool_shelf_sources.md`, and a leftover `digest_input.md` (raw transcript; deletion is Rizwan's call). `plan_requests.md` does not exist yet, because no "for next time" request has been made.

**Protected files:**

| File | md5 | Rule |
|---|---|---|
| `SOUL.md` | `2a1839ce7f3b9f5d489568e236fc2771` | Rizwan's file. Backups in `~/shadow-work/tier/backup/`. Do not edit without his request. |
| `knowledge/instructions.md` | `f893757e84cc36d8acc2d6386e380ad8` | His hand edit. Do not edit. |
| `knowledge/project_context.md` | `03606dcaebd49f5a3d34f569978de21d` | Changes only through a saved recap. |
| `memories/USER.md` | `28a37627d43ac236c5e70aad33cb8474` | Two `[stated]` entries only. |
| `knowledge/state_card.md` | varies | Rebuilt by gates and saves; expected to change. |

**Spend:** $7.71 of the $12 OpenRouter monthly cap.

**Sessions:** 5 in the store (Rizwan's real Telegram session and cron-run sessions). No test content (`ZQXCANARY` count 0).

## 4. Pending

### A. Rizwan (his time or decisions; do not do these for him)
1. **Send `/new` in Telegram, then have one real session:** say "start", tell a story, say "red", say "for next time, …". This unlocks the first real-use check (B1).
2. **Discord 10-minute outdoor walk** on mobile data (optional latency numbers with `shadow-voice-latency --since "<UTC>"`).
3. **Confirm the idle unload:** send a voice note, wait 6 minutes, run `nvidia-smi` in WSL. GPU use should drop by about 2 GB.
4. **Decisions only he can make:**
   - Move the unrelated keys out of `D:\Hermes\.env`, and the PDFs in `Project Files\` and `~/shadow-src/extract/`.
   - Delete the empty `skills/autonomous-ai-agents/` husk.
   - Delete `knowledge/digest_input.md`.
   - Give the agent the vision tool for scoreboard photos (yes or no).
   - Lower the OpenRouter cap (current spend is $7.71 of $12).

### B. Z.ai (builder), in priority order
1. **B1: first real-use verification** (after A1). Confirm a digest and the next-session plan appear for the real session. Read them for invented detail. Confirm the `Plan/` and `Digests/` notes reach the vault. Watch that "deep review" and "for next time" still trigger on the current SOUL.md. If a skill misses, propose a one-line pointer to Rizwan (SOUL is his file; do not edit it).
2. **B2: Housekeeping when convenient.** Prune `~/shadow-work/` but keep `tier/backup/` (the SOUL rollback path). Keep the parked NeuTTS stack (`~/.neutts-venv`, `~/.local/share/shadow-neutts/`, HF token) unless Rizwan says otherwise.
3. **B3: Docs.** Add a pointer in BUILD_LOG sections 1, 4 and 5 only where a newer change supersedes them. Do not rewrite history.

### C. Watch items (no action unless seen again)
- "Red" was acknowledged, but the same story continued (seen once). A fix would be a change to Rizwan's SOUL.md, so it's his call.
- Options spoken aloud sometimes run together. Check in voice.
- Telegram polling blips (transient, self-recovering).
- Qwen host speed varies (about 1.7–3.5 s per reply through Hermes).
- `cron doctor` shows "catch-up after missed fire" warnings after the laptop sleeps. These are expected and clear on the next on-time fire. Not a fault.
- Whisper first-load after an idle unload takes a few seconds (expected).

## 5. Traps already found (do not rediscover)
1. `hermes cron run` on a paused job exits 0 without running. Use `shadow-cron-trigger`, which checks `enabled` and launches detached. Triggered jobs therefore stay enabled with a far-off schedule.
2. Per-job toolsets are only set by editing `cron/jobs.json` under its lock (`cron/.jobs.lock`), with a backup.
3. Reasoning keys live under `agent:` (`agent.reasoning_effort`, `agent.reasoning_overrides`). `hermes_constants.resolve_reasoning_config` reads only those, so a top-level `reasoning_effort` is silently ignored. Qwen needs `none`; `low` and `minimal` are ignored by it.
4. The agent has no terminal. It cannot copy files, and re-typing a large file silently loses text. Anything byte-exact must be a script.
5. Rizwan edits `SOUL.md` and `instructions.md` by hand. Check md5s before changing anything near them.
6. Config torn writes have happened. Use validated atomic writes, back up first, and re-read keys after restart.
7. PowerShell inline quoting breaks WSL commands. Put scripts under `\\wsl$\Ubuntu\home\rizwa\...` and run `wsl -e bash -l <script>`.
8. Always test the agent with `shadow chat -Q --oneshot -q "..."`. A bare `shadow` opens an interactive session.
9. Regex graders misfire. Read the model's replies when judging behaviour.
10. Skills' top directory gets widened to 0700 by Hermes sync on use. Protection is read-only skill contents, md5s, `background_review: false` and the curator paused.
11. Platform INFO logs go to `$P/logs/agent.log`; the journal carries WARNING and above only.
12. `.env` CRLF line endings corrupt tokens: fix with `sed -i "s/\r$//"` if seen.
13. NeuTTS side venv pins are load-bearing (torchao 0.17.0, tokenizers 0.22.0, huggingface_hub<1.0, transformers<5). Rebuild with one resolver pass, never piecemeal.

## 6. Hard gates
Stop and report to Rizwan if: a protected md5 differs from section 3 without his say-so; `config.yaml` gains `anthropic/` or `x-ai/`; the enabled toolsets differ from the five; `shadow-leak-scan` hits anything in an output, the vault or a git diff; `ZQXCANARY` appears in live data, the vault or GitHub; a test would push the month past $12; a task fails twice; conflict markers appear in the vault.

## 7. Verify the current state (WSL)
```bash
P=~/.hermes/profiles/shadow
shadow cron list ; shadow cron doctor
shadow config get model.default ; shadow config get stt.local.model ; shadow config get stt.local.unload_after_idle_seconds ; shadow config get tts.edge.voice
shadow tools list | grep -c enabled        # 5 per platform
grep -cE "anthropic/|x-ai/" $P/config.yaml # 0
cat $P/gateway_voice_mode.json             # telegram off, discord off
( cd $P && md5sum SOUL.md knowledge/instructions.md knowledge/project_context.md memories/USER.md )
shadow-cost
```

## 8. Rollback anchors
- **SOUL.md:** `~/shadow-work/tier/backup/` (his rewrite `f27b05e4…`, full original `81c67e40…`). Only with Rizwan's agreement, then a gateway restart in a quiet window.
- **Models and tier change:** `~/shadow-work/tier/backup/config.yaml.pre-tier`, then re-set `agent.reasoning_overrides` and `agent.reasoning_effort: low`.
- **Idle unload:** `shadow config set stt.local.unload_after_idle_seconds 0`, then restart the gateway.
- **Full profile:** latest `~/backups/shadow-YYYYMMDD.zip` (excludes `.env`).

## 9. Repo
Latest commit: `109fd99` (14 Oct, docs: Telegram text-only, STT idle unload, Ollama result). `BUILD_LOG.md` is the full record. The live copies of the tools are in `~/.local/bin`, `~/.local/lib/shadow_export` and `$P/scripts`; `tools/shadow/` is the source copy, so keep the two in sync.
