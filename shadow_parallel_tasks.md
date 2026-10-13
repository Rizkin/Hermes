# PARALLEL TASK BOARD: Shadow_work remaining work (B · C · D)

> Paste into Z.ai. **You (Z.ai main session) are the ORCHESTRATOR.** Hand each `L` task to a separate lower-model worker agent, running as many in parallel as the waves allow. Do `O` tasks yourself.
> This board **replaces the stop points** in `shadow_master_handover.md` Parts B–D. The master handover stays the reference for detail: formats, rules, acceptance criteria. Where the two differ, this board wins.

## 1. Decisions (final, do not ask again)

**Deep review (N1):**

| Setting | Value |
|---|---|
| Gate | runs every **3 h** |
| Trigger | **≥150 user turns OR ≥300K conversation tokens** (characters ÷ 3.8) since `last_review_at`, OR the flag file present |
| Spacing | at least **24 h** between runs |
| Monthly cap | at most **4 runs** a calendar month |
| Active guard | skip if the last user message was **under 30 min** ago (retry at the next tick) |
| Flag minimum | a flagged review needs **≥10 user turns** |
| Model | Opus 5.5, reasoning **low** |
| Job toolsets | `file, session_search, skills` |

**Obsidian export (O1):**
- folder `Shadow_work/`
- **backfill real sessions**
- **delete a note when its session is deleted**
- **no** `Reference/` folder
- **no** `.base` view
- runs every 30 min
- format exactly as in master handover Part C, minus Reference/ and .base

**Stops (minimal):**
- (a) automatic **hard-gate failures** (section 4)
- (b) the **Discord live session**, which needs Rizwan physically there

Everything else runs without asking:
- builds and tests
- vault write
- go-live
- docs commit + **push to the private `Rizkin/Hermes` repo**

**Rizwan's prerequisite:** the vault remote must be tokenless before any vault write. If it isn't, only task V-W waits; everything else continues.

## 2. Paths, roles, locks

**Paths:**
- `$P=~/.hermes/profiles/shadow`
- `$W=~/shadow-work` (scratch and staging, outside the profile)
- `$V=/mnt/c/Users/rizwa/Documents/ObsidianVault`
- `$H=/mnt/d/Hermes`

**Roles:**
- **ORCH (`O`):**
  - holds every lock
  - is the only one who writes config, cron, the skills dir, the vault, `~/.local/bin`, docs or git, or restarts the gateway
  - merges worker outputs and runs the hard gates
- **WORKER (`L`):** runs exactly one task card. Every worker prompt starts with this contract:

> **WORKER CONTRACT.**
> - Read only the inputs listed.
> - Write **only** inside `$W/<TASK-ID>/`.
> - Never run: `systemctl`, `git`, `shadow config set`, `shadow cron create/edit/resume/pause/run`, `chmod` on `$P`, or any write to `$P`, `$V`, `$H` or `~/.local/bin`.
> - Never open the live `$P/state.db`; use the snapshot in `$W/fixtures/`.
> - Never print secrets; redact `.env` with `sed 's/=.*/=<x>/'`.
> - Make no live model calls unless the card says so.
> - If anything is ambiguous or a check fails, stop and write `STATUS: FAILED` plus the question.
> - Finish by writing `$W/<TASK-ID>/report.md`: first line `STATUS: DONE` or `STATUS: FAILED`, then evidence (commands run and trimmed output).

**Locks** (one holder at a time, ORCH only):

| Lock | Covers |
|---|---|
| `L-CFG` | config.yaml and gateway restarts |
| `L-CRON` | cron jobs |
| `L-SKILLS` | the skills dir |
| `L-LIVE` | anything that creates live sessions or spends model money |
| `L-VAULT` | writes into `$V` |
| `L-DOCS` | `$H` docs and git |

**Shared interfaces.** Fixed now, so workers can build pieces in parallel:
- **Gate CLI:** `shadow-retro-gate --db PATH --state PATH --flag PATH [--now ISO] [--trigger-cmd "CMD"] [--dry-run]`
  - prints one JSON line: `{"decision":"trigger|skip","reason":…,"turns":N,"tokens":N}`
  - exit code 0 means a successful decision
  - state and flag are updated **only** if `--trigger-cmd` exits 0
- **Export modules** (Python 3, stdlib only):
  - `render.py`: `render_session(sess:dict, msgs:list[dict]) -> (relpath, text)`, `render_day(date, items) -> (relpath, text)`, `render_index(ctx) -> (relpath, text)`, `render_status(md_text, synced_at, md5) -> (relpath, text)`, `render_status_history(path) -> (relpath, text)`, `render_review(candidate_meta) -> (relpath, text)`
  - `writer.py`: `sync(files:dict[relpath,text], out_root, delete_scope:list[str], dry_run) -> {"written":n,"unchanged":n,"deleted":n}`
- **Export CLI:** `shadow-vault-export --db PATH --knowledge PATH --out PATH [--exclude-file PATH] [--now ISO] [--dry-run]`. `--out` is **required**; there is no default.
- **Canary:** every fabricated test item contains the token `ZQXCANARY`, so the cleanup search is a single grep.

## 3. Task board

**Columns:** Tier `L` = lower-model worker, `O` = orchestrator. "Deps" = must be DONE first. All outputs go in `$W/<ID>/` unless stated.

### Wave 0: Setup (O, serial, ~5 min)
| ID | Tier | Lock | Deps | Task | Done when |
|---|---|---|---|---|---|
| W0.1 | O | — | — | Create the `$W` tree. Write `$W/CONTRACT.md` (the contract above) and `$W/DECISIONS.md` (section 1). | files exist |
| W0.2 | O | — | — | Take a consistent snapshot: `sqlite3 $P/state.db ".backup $W/fixtures/state.snapshot.db"`. Record a baseline into `$W/baseline/`: md5s of SOUL.md, instructions.md, project_context.md, USER.md and every SKILL.md; redacted `config.yaml`; `shadow cron list`; `shadow tools list` for cli/telegram/discord; `ls -la $P/skills`. | snapshot opens; baseline files present |

### Wave 1: Read-only recon and drafts (all parallel, 14 workers)
| ID | Tier | Deps | Task | Output / done when |
|---|---|---|---|---|
| A1 | L | W0 | **Close M4.3.** In `$P/logs/agent.log` and `journalctl --user -u hermes-gateway-shadow`, find Rizwan's two Telegram voice notes ("start", "red"). Show the whisper transcription lines, the TTS reply lines, and the agent's reply text to "red". | report: the opening went out as audio, and "red" dropped the line (quoted) |
| A2 | L | — | Run `shadow-cost`; record spend and cap. | report with the numbers |
| S1 | L | W0 | From the snapshot, dump `.schema` and, for the tables `sessions`, `messages`, `session_model_usage`, list the columns with types and an example row. **Redact message content** (first 20 chars + `…`). | `schema.md` |
| S2 | L | W0 | Session inventory from the snapshot: id, start, end, source/platform, title, user-turn count, model(s). | `sessions.csv` |
| S3 | L | W0 | Find from the schema, source and logs how to detect: platform (telegram, discord-voice, discord-text, cli), voice-origin messages, cron/gate/retro-job sessions, and talk vs desk mode (if detectable). Cite source file:line. | `mapping.md` |
| S4 | L | S2 | **Classify** each session as REAL or TEST. TEST means any of these: a builder script or acceptance test (titles or content like "slot OK", "start" + "red" only, scripted dumps), **< 4 user turns**, cron/job sessions, or created by the builder. List the borderline cases separately. | `classification.csv`, `exclude.txt` (TEST ids) |
| V1 | L | — | **Vault recon (read-only):** obsidian-git settings from `$V/.obsidian/plugins/obsidian-git/data.json`; `git -C $V remote -v` piped through `sed -E 's#//[^@/]+@#//<redacted>@#'` (report only whether credentials are present); whether `$V/Shadow_work` exists; whether `$V` has conflict markers. | `vault_recon.md` with **TOKENLESS: yes/no** |
| R1 | L | — | Cron reference card from the N0 findings and `website/docs/user-guide/features/cron.md`: exact commands for a no-agent script job, paused create, `cron run`, the model/provider pin, per-job `enabled_toolsets`, Telegram delivery, pause/resume, list. | `cron_ref.md` with line citations |
| K1 | L | — | Read `$P/skills/recap/SKILL.md`. Write the **smallest** edit so that "save recap" promotes an existing `project_context.new.md`: show the diff, wait for "save", dated backup `project_context.YYYYMMDD-HHMM.md`, then promote. Also record the backup filename pattern. | `recap.SKILL.md.new` + `recap.diff` |
| K2 | L | — | Draft `deep-review/SKILL.md` to match the existing skill frontmatter format and the master handover Part B N1 "Trigger B" rules (queue a review on request, or offer one on a contradiction, ≥3 pending inferences, or the same correction twice; write the flag file with reason and timestamp; reply "Deep review queued."; never call a model or cron). | `deep-review.SKILL.md` |
| P1 | L | — | Draft the **retrospective job prompt** (≤ 60 lines) from master handover Part B N1 (Inputs, Output 1, Output 2, Never list) and section 1 here. | `retro_prompt.md` |
| G0 | L | — | Write `leak_scan.py DIR`. It flags: `.env`-style `KEY=` lines with long values; `sk-`, `ghp_`, `gho_`, `github_pat_` and Telegram/Discord token patterns; the first 3 lines of SOUL.md (passed in a file); tool-call JSON (`"tool_calls"`, `"function":`); and `ZQXCANARY`. Self-test it on a temp dir with planted samples. | script + self-test PASS |
| DP1 | L | — | One-page **phone test card** for the Discord walk: V1–V8 from master handover Part D, D4, in plain words Rizwan can read while walking. | `discord_card.md` |
| DP2 | L | — | Write `latency.py`: parse the agent and gateway logs for one Discord voice turn and print the end-of-speech → STT → LLM → TTS → playback timings. Test it on any existing voice-turn log lines. | script + sample output |

### Wave 2: Build in staging (all parallel, 7 workers; no live data)
| ID | Tier | Deps | Task | Done when |
|---|---|---|---|---|
| T0 | L | S1, S3 | **Fixture builder** `make_fixtures.py`: create `$W/fixtures/synthetic.db` with the **real schema** (from the snapshot's `.schema`) and fake sessions (`ZQXCANARY` in their content). Scenarios: quiet; 149 turns; 150 turns; 300K-token single session; last message 10 min ago; flag + 9 turns; flag + 12 turns; 4 runs already this month; month rollover; cron/job sessions that must be excluded; a telegram voice session; a discord-voice session; a cli desk session; a session to be deleted. | db created; scenario list printed |
| BG1 | L | S1, R1 | **Gate script** `shadow-retro-gate` (interface in section 2), implementing every section 1 rule. Writes only the state JSON and removes the flag file. | `--dry-run` works on the snapshot |
| CR1 | L | S1, S3 | `render.py` → `render_session` per master handover Part C (frontmatter, H1, links, transcript **user + assistant only**, `(voice)` marks, generated-note banner). Golden-file tests. | tests pass |
| CR2 | L | S1, K1 | `render.py` → `render_day`, `render_index`, `render_status`, `render_status_history` (uses the K1 backup pattern), `render_review`. Golden tests. | tests pass |
| CW1 | L | — | `writer.py` + the `shadow-vault-export` CLI (section 2 interface):<ul><li>idempotent: rewrites only when content changed</li><li>atomic temp file + rename</li><li>LF, UTF-8, no BOM</li><li>Windows-safe names</li><li>deletion **only** under `Sessions/` and `Days/` for session ids no longer in the db</li><li>skips sessions active within 20 min</li><li>applies `--exclude-file`, excludes cron sessions</li><li>log line with counts only</li></ul>Use stubs for the renderers until CR1/CR2 land. | unit tests pass with stubs |
| DOC1 | L | — | Draft BUILD_LOG sections "Deep retrospective" and "Obsidian export" with `<FILL>` placeholders, §10 verification lines, cheat-sheet blocks, and a README fix (remote = private `Rizkin/Hermes`; list the handover files; superseded ones marked). | draft files |
| DOC2 | L | — | Draft BUILD_LOG "Discord voice" section skeleton with `<FILL>`. | draft |

### Wave 3: Integrate and test in staging (parallel, 3 workers; no live data)
| ID | Tier | Deps | Task | Done when |
|---|---|---|---|---|
| BG2 | L | T0, BG1 | Run the gate against `synthetic.db` for **every** scenario with `--trigger-cmd true`, and once with `false`, which must leave the state unchanged. Expected: trigger at 150 turns, at 300K tokens, and on flag + 12 turns. Skip at 149, at 10 min ago, on flag + 9, at 4 runs this month, within 24 h of the last review, and for cron-only volume. The monthly counter resets on rollover. | a scenario matrix with every row PASS |
| CW2 | L | T0, CR1, CR2, CW1 | Wire in the real renderers and run export on `synthetic.db` into `$W/CW2/out/`. Check: the second run reports 0 writes; a continued session rewrites only its own note; deleting a session in a **copy** of synthetic.db removes its note and updates its day note; the active session is skipped; filenames are Windows-safe; every YAML frontmatter parses. | matrix PASS |
| CW3 | L | CW2, G0, S4 | Run export on the **real snapshot** with `--exclude-file exclude.txt` into `$W/CW3/out/`. Run `leak_scan.py` over the output. Count notes per type, and list the sessions exported vs excluded. | leak scan 0 hits; counts match the REAL rows of `classification.csv` |
| CW4 | O | CW3 | ORCH quality review: read the index note, one status note, and 3 session notes (one telegram voice, one cli, one longest). Check transcript fidelity against the snapshot and that no system or tool text leaked. | ORCH notes PASS |

### Wave 4: Install everything paused (O, serial, ~10 min)
| ID | Lock | Deps | Task | Done when |
|---|---|---|---|---|
| I1 | L-SKILLS | K1, K2 | Unlock the skills dir per R2. Install `deep-review/SKILL.md` and the recap edit. Re-lock. Record the new md5s in `$W/baseline/skills_after.md5`. | only those 2 files differ from the baseline |
| I2 | — | BG2, CW2 | Install `shadow-retro-gate` and `shadow-vault-export` (+ modules) into `~/.local/bin/` (`chmod 755`). | `--help` works |
| I3 | L-CRON | R1, P1, I2 | Create the gate (no-agent, every 3 h), the retro job (Opus pin, low reasoning, 3 toolsets, Telegram DM, P1 prompt) and the export job (no-agent, every 30 min, `--out $V/Shadow_work --exclude-file <installed exclude.txt>`). **All three PAUSED.** Initialise `retro_state.json` with `last_review_at` = now and `runs_this_month` = 0. | `shadow cron list` shows 3 paused jobs with the right details |
| I4 | L-CFG | I1 | If new skills need it, restart the gateway, **but only if no user message has arrived in the last 15 min**. Otherwise wait and re-check every 10 min. Then re-verify config keys, toolsets and protected md5s against the baseline. | all equal to the baseline (except the 2 skills) |

### Wave 5: Live tests (single `L-LIVE` lane, serial; budget ≈ $1)
| ID | Deps | Task | Done when |
|---|---|---|---|
| L1 | I1, I4 | **T-flag:** in a CLI session on main, say "deep review". | the flag file exists with reason and timestamp; the reply is "Deep review queued."; the log shows **no** opus call and no cron command |
| L2 | L1 | Delete the flag. Create **one scripted test session** of about 25 user turns on main. Include `ZQXCANARY` details, one contradiction with project_context, one correction, a dial change and one "red". Set `last_review_at` to just before it. | session exists |
| L3 | L2 | **Run the retro job by hand** (`shadow cron run <retro_id>`). | log shows `claude-opus-5.5` and only the 3 toolsets; `project_context.new.md` reflects the session, flags the contradiction, tags inferences and invents nothing; the Telegram message is ≤ 1,000 chars and plain text; the live project_context, USER.md and memory md5s are unchanged |
| L4 | L3 | **T-stack:** run it again with the candidate present. | it builds on the candidate and nothing is lost |
| L5 | L4 | **T-save:** in a CLI session on main, say "save recap" → diff → "save". | a dated backup exists; the candidate is promoted only after "save" |
| L6 | I3 | **Gate chain:** create a temporary no-agent `echo` job, paused. Run the installed gate on the **live** db with `--trigger-cmd "shadow cron run <echo_id>"` after temporarily setting `last_review_at` to make it trigger. Confirm the echo job ran and the state updated. Restore the state and delete the echo job. Then run the gate with `--dry-run` on the live db. | chain proven; dry-run decision is "skip" |
| L7 | L5, L6 | **Cleanup:**<ol><li>restore project_context from the L5 backup; its md5 must equal the baseline</li><li>delete the candidate(s), the flag and the test session(s) (R3 method)</li><li>reset `retro_state.json` (`last_review_at` = now, runs 0)</li><li>grep `ZQXCANARY` across the live db (read-only), `$P` and `$W/CW3/out` → **0**</li><li>confirm all 3 jobs are still paused</li></ol> | all checks pass |

### Wave 6: Vault write and go-live (O, serial)
| ID | Lock | Deps | Task | Done when |
|---|---|---|---|---|
| V-W0 | — | L7, V1 | Re-check that the remote is tokenless (V1 method). **If not, stop V-W and tell Rizwan.** B can still go live. | TOKENLESS: yes |
| V-W1 | L-VAULT | V-W0, CW3, CW4 | Take a fresh snapshot (W0.2 method). Run S4's rules on it. Run export on the snapshot into `$W/VW1/out/` and run `leak_scan.py` → 0 hits. **Then** run it into `$V/Shadow_work` with the same args. | written count = CW3 count ± new real sessions; leak scan 0 hits |
| V-W2 | — | V-W1 | Run again: 0 writes. After the next obsidian-git cycle (≤ 15 min), confirm `Shadow_work/` is on GitHub with `gh api repos/Rizkin/obsidian-vault/contents/Shadow_work` (print no token). Check `$V` for conflict markers. | present; no conflicts |
| GL1 | L-CRON | L7, V-W2 (or V-W0 failed) | **Resume the gate job.** If V-W2 passed, **resume the export job.** The retro job **stays paused permanently.** Show the next run times in IST. | `shadow cron list` correct |

### Wave 7: Docs and push (workers fill in parallel, then O merges)
| ID | Tier | Deps | Task | Done when |
|---|---|---|---|---|
| DOC3 | L | GL1 | Fill in DOC1's `<FILL>`s from the task reports: job ids, thresholds, costs (A2 + live spend), test matrices, M4.3 close (A1), deviations. | filled drafts |
| DOC4 | O (L-DOCS) | DOC3 | Merge into `$H/BUILD_LOG.md` (append, with pointers), the cheat sheet and README. Run `leak_scan.py` on `git diff`. Commit, then **push to the private `Rizkin/Hermes`**. | push OK; leak scan 0 hits |

### Wave 8: Discord live (the one scheduled stop; needs Rizwan, about 40 min)
| ID | Tier | Task |
|---|---|---|
| D-0 | O | Tell Rizwan the board is ready for the walk. **Pause the gate and export jobs** (so test sessions aren't counted or exported). |
| D-3 | O | D3 text smoke in `#shadow-text` (master handover Part D). |
| D-4 | O + Rizwan | D4: V1–V8 using the DP1 card, plus the 10-min walk. Run DP2 `latency.py` after each test. |
| D-5 | O | D5 tuning, only for what D4 showed. Options are in Part D; apply the defaults it recommends and record them. |
| D-6 | O | Cleanup: delete D test sessions, canary search, md5s. **Resume the gate and export jobs.** DOC2 is filled by a worker; ORCH merges, leak-scans, commits and pushes. |
| HB | O | **Final hand-back** to Rizwan, covering:<ul><li>a status table across all parts</li><li>live job ids and next run times</li><li>spend and the projection (≈ $6.50–7.20/month at most)</li><li>deviations</li><li>Rizwan-only open items: R4 exposure moves, vision toolset, lowering the OpenRouter cap</li><li>the TEST sessions excluded from the vault (from S4), so he can ask for any of them to be included</li></ul> |

**Maximum parallel width:** Wave 1 = 14 workers, Wave 2 = 7, Wave 3 = 3, Wave 7 = 1–2. Waves 4–6 and 8 are orchestrator-serial by design (locks).

## 4. Hard gates: automatic STOP and report to Rizwan
Stop and report if any of these happen:
1. Any protected md5 drifts, except the 2 skills changed in I1.
2. `grep -nE "anthropic/|x-ai/" $P/config.yaml` returns anything.
3. Toolsets differ from the baseline.
4. `leak_scan.py` hits anything in any output, the vault, or a git diff.
5. `ZQXCANARY` is found after L7, in the vault, or on GitHub.
6. A job is resumed before its wave.
7. The vault remote has credentials at V-W0. In that case stop only the V-W tasks.
8. Live test spend exceeds **$2**, or projected monthly spend exceeds **$12**.
9. A worker returns FAILED twice on the same task.
10. Conflict markers appear in `$V`.
11. A user message arrives during a planned gateway restart window. Defer the restart; don't stop.

