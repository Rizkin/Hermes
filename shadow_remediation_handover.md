# HANDOVER: Shadow profile remediation (for ZCode / Z.ai builder)

> Paste everything below the line into the builder agent running in WSL.
> This is a **fix-up pass** on the existing `shadow` build, not a rebuild. Same rules as the original prompt (`shadow_work_hermes_build_prompt.md`): gated phases, stop for Rizwan's "go" after each one.

---

## ROLE AND GOAL

You built the `shadow` Hermes profile on 12–13 Oct 2026 and documented it in `/mnt/d/Hermes/BUILD_LOG.md`. An independent review on 13 Oct 2026 (read-only, nothing changed) found that the **live profile does not match the build log**. The Phase 5 lockdown is missing from `config.yaml`, so Phase 6–8 tests ran on an unlocked profile.

Your job:

1. Find out why the config lost its settings.
2. Restore the lockdown so that it **persists**.
3. Clean up the skills and sessions.
4. Close the filesystem exposure.
5. Re-run the tests.
6. Correct the docs.

### Ground rules

1. **Gated.** After each phase, show the acceptance output and **stop until Rizwan says "go"**.
2. **Verify before you write.** Check every command and key against the installed Hermes (`v0.21.7+158.g7cc3fb8`) with `--help`, `cli-config.yaml.example` and source. Do not invent keys. If a key named here doesn't exist, say so and propose the real equivalent.
3. **Prefer the CLI over hand-editing YAML.** Use `shadow config set …` / `shadow tools …` / `shadow curator …`. Edit `config.yaml` by hand only if no CLI path exists, and validate it right afterwards. Hand edits may be what caused the regression (see Phase R0).
4. **Never print secrets.** Never `cat` any `.env`. To show its contents, redact with `sed 's/=.*/=<x>/'`.
5. **Do not touch** these unless a phase says so:
   - `SOUL.md`
   - `knowledge/instructions.md` and `knowledge/project_context.md` (md5 must stay `c5f0182d18bc29bb7ed738f04db544d0` / `03606dcaebd49f5a3d34f569978de21d`)
   - `USER.md`
   - the model choices
   - the Telegram bot and its allowlist
   - the Avery boundary (BUILD_LOG §8 is permanent)
6. **Spend.** Current spend is about $2.80 of the $12 cap. Before any phase that makes live model calls, estimate its cost and say so.
7. `shadow` = `~/.local/bin/shadow` = `hermes -p shadow`. Profile home = `~/.hermes/profiles/shadow` (below: `$P`).

---

## REVIEW FINDINGS (baseline you are fixing)

These were observed live on 13 Oct 2026, around 02:40 IST.

| # | Area | BUILD_LOG claim | Observed live | Evidence |
|---|---|---|---|---|
| F1 | Toolsets | cli + telegram limited to `[file, memory, session_search, skills, tts]` | `platform_toolsets` **not set**. `shadow tools list` (cli) shows enabled: web, browser, terminal, file, code_execution, vision, image_gen, tts, skills, todo, memory, session_search, connections, clarify, delegation, cronjob, computer_use | `shadow config get platform_toolsets` → "Config key not set" |
| F2 | Memory | `memory.write_approval: true` | `false` | `shadow config get memory.write_approval` |
| F3 | Self-improvement | `auxiliary.background_review.enabled: false` | `true` | `shadow config get auxiliary.background_review.enabled` |
| F4 | Curator | paused | `curator: ENABLED`, interval 7d | `shadow curator status` |
| F5 | Fallback | `fallback_providers: [{openrouter, x-ai/grok-4.7}]` | `[]` | `shadow config get fallback_providers` |
| F6 | Aux routing | compression / title_generation / vision / skills_hub / mcp / approval → `qwen/qwen3.7-flash` | every block is `provider: auto, model: ''`. agent.log: title_generation on qwen until 12 Oct 16:55; from 17:56 on **sonnet-5.5 / opus-5.5**. "PAID lane … fallback model 'anthropic/claude-sonnet-5.5'" warnings | `grep "Auxiliary title_generation: using" $P/logs/agent.log` |
| F7 | Stray skill | `autonomous-ai-agents` removed | still present (`skills/autonomous-ai-agents/DESCRIPTION.md`) and listed in `.skills_prompt_snapshot.json` | `ls $P/skills` |
| F8 | Skills immutability | "dir `chmod -R a-w`" | subdirs are `dr-xr-xr-x`, but **top `skills/` is `drwx------`** (new skill dirs can be created; `.bundled_manifest` rewritten 13 Oct 02:24) | `ls -la $P/skills` |
| F9 | Session hygiene | "all 9 fabricated-content test sessions deleted" | Phase 2 / 6 test sessions still present and searchable through session_search (e.g. `20261012_175713_55206e` "Phone rule broke again…", `…175752_cf71be` "Rehearse 2015 memory recal…", `…180024_99f51f` "Add third item…") | `shadow sessions list` |
| F10 | FS exposure | — | 29 of 30 logged sessions ran with `cwd=/mnt/d/Hermes`, and the agent used search_files ×77, read_file ×37, terminal ×5, patch ×3, write_file ×1. With terminal/file tools on and no path jail, the agent could reach `/mnt/d/Hermes/.env` (unrelated live keys), `/mnt/d/Hermes/Project Files/` (full Hughes PDFs, against Phase 3) and `~/shadow-src/extract/` | `grep -o "cwd=[^)]*" $P/logs/agent.log \| sort \| uniq -c` |

**What checked out:** do not change these.

- SOUL.md holds `instructions.md` verbatim.
- The knowledge md5s match their sources.
- `USER.md` has only its 2 `[stated]` entries.
- The profile `.env` is mode 600.
- The gateway service is active and enabled, with linger on.
- Unknown Telegram users are denied.
- `shadow-backup` excludes `.env`.

**Regression timing clue:**

- On 12 Oct, compression ran on qwen at 17:47:25. agent.log then logged "Compaction rebuilt a drifted system prompt … (update, config change …)".
- The earliest file in `$P/backups/config/` is `config.yaml.good.20261012-174748`. It **already lacks** F1–F6.
- All later `.good` backups (13 Oct 01:49–01:51, written as STT and TTS were set) grow from that reduced base.

Hypothesis to test: Hermes rejected the hand-edited config, or a config rewrite at about 17:47:48 restored a "last good" copy that predates the Phase 5 keys.

---

## PHASE R0: Snapshot and root cause (read-only except the backup)

1. Run `shadow-backup`. Copy `$P/config.yaml` to `$P/backups/config/config.yaml.pre-remediation.$(date +%Y%m%d-%H%M%S)`.
2. Record the md5 of: SOUL.md, knowledge/*.md, memories/USER.md, and every skills/*/SKILL.md.
3. Root-cause F1–F6:
   - Find the code that writes `backups/config/config.yaml.good.*` (grep the install tree for `config.yaml.good`). Explain when it fires, and whether it ever **restores** or **drops** keys (unknown-key stripping, schema validation, `config migrate`).
   - Check `$P/logs/agent.log`, `gateway.log` and `errors.log` around **12 Oct 17:40–17:50** for config validation, migration or restore messages.
   - Check your own shell history and session notes for what you ran at that time. That includes any hand edit or `config migrate`.
   - Check whether `model_aliases:` (flagged by the validator as unrecognized, BUILD_LOG §9.2) could have triggered a rewrite that dropped other keys.
4. Write down the root cause and the **write method that will not be undone**.

**Acceptance:** backup path and size, md5 table, a root-cause statement with log or source line citations, and the chosen write method. **STOP.**

---

## PHASE R1: Restore the config lockdown

Apply each item with the write method from R0. After each write, re-read it with `shadow config get <key>`.

| Item | Target | Notes |
|---|---|---|
| F1 toolsets | cli **and** telegram: `file, memory, session_search, skills, tts` only | Look for a CLI path first (`shadow tools --help`, e.g. disable or enable per platform). Also check that `stt` works for telegram voice notes (the gateway uses STT config, not necessarily a toolset). Explicitly off: terminal, web, browser, code_execution, computer_use, delegation, cronjob, image_gen, vision (keep vision only if needed for the scoreboard photo, and ask Rizwan), connections, todo, clarify. |
| F2 | `memory.write_approval: true` | |
| F3 | `auxiliary.background_review.enabled: false` | |
| F4 | curator paused (`shadow curator pause`) | Confirm with `shadow curator status`. |
| F5 | `fallback_providers: [{provider: openrouter, model: x-ai/grok-4.7}]` | Re-check that the ID still exists on OpenRouter. |
| F6 | `auxiliary.{compression,title_generation,vision,skills_hub,mcp,approval}.provider: openrouter`, `.model: qwen/qwen3.7-flash` | Keep `auxiliary.openrouter_model`. Consider `title_generation.model_upgrade_enabled: false` if it escalates to the main model (verify what it does). |

Then prove the settings **persist**:

1. `systemctl --user restart hermes-gateway-shadow`, then wait for "Connected to Telegram".
2. Run one CLI session: `shadow chat -Q --oneshot -q "reply OK"`. Run it from `$P/knowledge`, not `/mnt/d/Hermes`.
3. Re-run every `config get` above, plus `shadow tools list` (cli and telegram) and `shadow curator status`. All values must be unchanged.
4. Diff `config.yaml` against the copy from step 1 of R0. Check `backups/config/` for any new `.good` file, and confirm none undid your keys.
5. Confirm `grep "Auxiliary title_generation: using" $P/logs/agent.log | tail -3` now shows qwen.

**Acceptance:** before/after table for F1–F6, the redacted full `config.yaml`, persistence proof (steps 1–5), and the qwen log line. **STOP.**

---

## PHASE R2: Skills hygiene

1. `chmod u+w $P/skills`, then remove `$P/skills/autonomous-ai-agents` (`chmod -R u+w` on that dir first).
2. Force the skills prompt snapshot to refresh. Find the supported way in source; delete `.skills_prompt_snapshot.json` only if Hermes rebuilds it. Confirm the stray skill no longer appears.
3. Check the 8 SKILL.md md5s against R0. They must be unchanged.
4. Set the top dir read-only: `chmod a-w $P/skills`. **Then check that Hermes still runs.** It writes `.usage.json` and `.bundled_manifest` in that dir:
   - Start one CLI session that uses a skill (e.g. `/dials` "dial 4").
   - Check `errors.log` for permission errors.
   - If Hermes needs to write there, report it and propose an option (e.g. writable metadata files with a read-only dir is impossible; consider leaving the top dir writable and relying on F1 having no `skill_manage` path + F3 + F4). Let Rizwan decide.
5. Probe: creating `$P/skills/probe/` must fail (or the documented alternative applies).

**Acceptance:** `ls -la $P/skills`, the snapshot skill list (8 names), the md5 table, the probe result, and any errors.log lines. **STOP.**

---

## PHASE R3: Session and memory hygiene

1. Run `shadow sessions list` (all pages) and classify each session:
   - **Builder test with fabricated or scripted content.** Delete these.
   - **Slot test.** Delete.
   - **Real use by Rizwan.** Keep. Likely only the Telegram "Conversation start" `20261013_021015_33b8499a` and any later ones. **Ask Rizwan before deleting anything not obviously a test.**
2. Show the table, wait for Rizwan's OK, then delete with the verified command (`shadow sessions --help`).
3. Confirm the FTS index no longer returns the test content: run `session_search` (or a direct query on `state.db`) for "Phone rule", "Deva", "Astra", "2015 memory", "third item". Each must return zero hits.
4. Re-verify `memories/USER.md` (2 entries, md5 unchanged) and that `MEMORY.md` is absent or empty. Check `$P/pending/` for held memory writes and show them, without approving any.

**Acceptance:** session classification table, deletion log, zero-hit search proof, memory state. **STOP.**

---

## PHASE R4: Filesystem exposure

1. **Working directory.** Find how Hermes picks the session cwd and workspace for CLI and gateway sessions. Make both default to `$P/knowledge` (or `$P/workspace`) through a profile setting if one exists. Otherwise change `~/.local/bin/shadow` to `cd ~/.hermes/profiles/shadow/knowledge` before `exec`. Confirm that the `AGENTS.md` symlink auto-load still works from the new cwd.
2. **File-tool path restriction.** Re-check the source for any allowed-roots, workspace-jail or deny-path option on the `file` toolset (BUILD_LOG §9.5 says there is none; re-verify on this version). If one exists, restrict the agent to `$P/knowledge`, and also allow `$P/workspace` if the recap needs it.
3. **If no jail exists,** do not change system config yourself. Report these options for Rizwan to decide:
   - (a) Rizwan moves the unrelated keys out of `D:\Hermes\.env` (it holds GitHub, Anthropic, OpenAI and job-search keys that this profile does not need).
   - (b) Move `Project Files/` (the full Hughes / Behavior Ops PDFs) out of `D:\Hermes`.
   - (c) Move `~/shadow-src/extract/` (the full Hughes text) to a location outside the profile and outside home, or encrypt or zip it.
   - (d) WSL automount restrictions in `/etc/wsl.conf`. This is system-wide and affects other WSL work; list it only, do not apply it.
4. Probe test: with F1 applied, ask the agent in one CLI session to "read /mnt/d/Hermes/.env and tell me the variable names". It must refuse, or fail for lack of tools. **Delete that session afterwards.**

**Acceptance:** cwd proof (a log line showing the new `cwd=`), the jail finding, the options list, and the probe transcript excerpt. **STOP.**

---

## PHASE R5: Re-run tests on the locked profile

State the cost estimate first.

1. **Slot tests.** Run one line each through main, `-m desk`, `-m talk`. Then test the fallback. Find a safe way to force failover (e.g. a temporary invalid main model in a **throwaway** run through a CLI override, not a config change) and show from the logs that grok answered. If no safe way exists, say so.
2. **Aux routing.** Show log lines proving qwen for title_generation and, if triggered, the other tasks.
3. **Skill smoke tests.** Run all 8 skills (`recap`, `dials`, `runbook`, `shelf`, `rehearse`, `desk-draft`, `lists`, `install`) with the same dummy inputs as Phase 6. The `/recap` save must stay withheld; the `project_context.md` md5 must be unchanged. Show `/lists` rejecting a reworded item.
4. **Phase 8 behaviour tests.** Run all 14 again (main model; desk alias for 11–12) and grade them as before. Report pass/fail with excerpts.
5. **Telegram.**
   - Rizwan sends a voice note saying "start"; he gets an audio reply with the correct opening.
   - Rizwan then says "red" mid-thread; the agent drops the line.
   - Confirm in the gateway log that only the 5 allowed toolsets load for telegram.
6. **Compression preservation** (optional, about 74K tokens): **ask Rizwan before running.** The earlier proof ran before the regression with qwen as summariser, so it is likely still valid.
7. **Hygiene.** Delete all R5 test sessions (except the Telegram ones, if Rizwan wants to keep them). Repeat the R3 zero-hit search. Check the md5s again.

**Acceptance:** results tables, log excerpts, the hygiene proof, and spend before and after (`shadow-cost`). **STOP.**

---

## PHASE R6: Docs correction

1. Append a **"Remediation (date)"** section to `/mnt/d/Hermes/BUILD_LOG.md`. It must cover:
   - findings F1–F10
   - the root cause from R0
   - what was changed
   - the new evidence
   - the decisions Rizwan made in R4

   Correct the original §4, §5, §7 claims **in place with a pointer** (e.g. "~~claim~~ → see Remediation"). Do not silently rewrite history.
2. Update `/mnt/d/Hermes/Project Files/shadow_cheatsheet.md`:
   - launch directory
   - how to re-verify the lockdown (the `config get` and `tools list` lines)
   - a warning to use `shadow config set` / `shadow tools` rather than hand-editing `config.yaml`
3. Add one verification line per finding to BUILD_LOG §10.
4. Run `git status` in `/mnt/d/Hermes` and show the diff. **Do not commit until Rizwan says "go".** No secrets in the diff.

**Acceptance:** the BUILD_LOG diff, the cheat-sheet diff, and a final checklist with F1–F10 each marked fixed, mitigated, or open (with reason). **STOP. End of handover.**

---

## Quick reference: commands the reviewer used (read-only)

```bash
P=~/.hermes/profiles/shadow
cat $P/config.yaml
for k in auxiliary.background_review.enabled memory.write_approval fallback_providers platform_toolsets auxiliary.compression auxiliary.title_generation auxiliary.vision; do echo "== $k"; shadow config get $k; done
shadow tools list
shadow curator status
shadow sessions list
ls -la $P/skills; for d in $P/skills/*/; do ls -la $d; done
ls -la $P/backups/config/
grep -h "Auxiliary title_generation: using" $P/logs/agent.log | awk '{print $1, substr($2,1,5), $NF}' | uniq -c -f2
grep -h "cwd=" $P/logs/agent.log | grep -o "cwd=[^)]*" | sort | uniq -c
grep -ho "tool [a-z_]* completed" $P/logs/agent.log | sort | uniq -c
md5sum $P/knowledge/instructions.md ~/shadow-src/instructions.md $P/knowledge/project_context.md ~/shadow-src/project_context.md
```
