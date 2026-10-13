# MASTER HANDOVER: Shadow_work on Hermes, all remaining work (for ZCode / Z.ai builder)

> Paste everything below the line into the builder agent running in WSL.
> This single file **replaces** the separate handovers `shadow_model_cost_handover.md`, `shadow_retrospective_handover.md`, `shadow_obsidian_export_handover.md` and `shadow_discord_voice_handover.md`. Their remaining phases are included below, unchanged in substance. The remediation handover (`shadow_remediation_handover.md`) is finished; its methods (R0 md5 baseline, R1 config-write method, R2 skills-dir permissions, R3 session deletion) are referenced throughout.

---

## 0. STATUS AND RUN ORDER

| Workstream | Phases | Status |
|---|---|---|
| Remediation | R0–R6 | ✅ done, signed off |
| Discord voice | D0–D2 | ✅ done: bot connected, Rizwan's numeric ID allowlisted, slash commands synced, discord toolsets locked |
| Model cost | M0–M1 | ✅ done: bake-off complete, all three candidates passed 16/16 |
| Model cost | M2 | ✅ **decided by Rizwan** (see section 1) |
| **Model cost** | **M3–M5** | ▶ **next** (Part A) |
| Deep retrospective | N0–N4 | then (Part B) |
| Obsidian export | O0–O4 | then (Part C) |
| Discord voice | D3–D6 | last (Part D), so the voice tests run on the final models and with everything else in place |

**Run strictly in this order:** A → B → C → D. Within each part, run the phases in order.

## 1. RIZWAN'S STANDING DECISIONS (do not re-open)

**Models:**
- main / `talk`: `deepseek/deepseek-v4.1-flash`
- `desk`: `deepseek/deepseek-v4-pro`
- `fallback_providers`: `moonshotai/kimi-k2.6`
- side tasks: `qwen/qwen3.7-flash`

**Claude:**
- **No Claude and no Grok in any interactive slot.**
- **The one exception** is the Part B deep-retrospective cron job, pinned to `anthropic/claude-opus-5.5`. It is triggered only by a threshold gate or by hand, never on a schedule.
- In BUILD_LOG, word this as: "No Claude in any interactive slot; one threshold-triggered deep-retrospective job."
- The pin lives in the cron job, not in `config.yaml`, so M3's `grep -nE "anthropic/|x-ai/" config.yaml` check must still return nothing.

**Data:**
- Host data policy: **cheapest host, any policy.** Rizwan accepts that some hosts may retain prompts or train on them; record this in BUILD_LOG.
- No `data_collection: deny`.

**Discord:**
- server "Herme's playground", text channel `shadow-text`, voice channel `walk`
- Rizwan's Discord ID is allowlisted by number
- phone: Voice Activity mode, noise suppression on, Android battery set to Unrestricted

**Obsidian:**
- vault `C:\Users\rizwa\Documents\ObsidianVault` (WSL `/mnt/c/Users/rizwa/Documents/ObsidianVault`)
- private repo `Rizkin/obsidian-vault`
- export is one-way into `Shadow_work/` only

**Avery:** the boundary (BUILD_LOG §8) is permanent.

## 2. GLOBAL GROUND RULES (apply to every part)

1. **Gated.** After **every** phase, show the acceptance output and **stop until Rizwan says "go"**. Never chain phases.
2. **Verify, don't invent.** Check every model ID, price, Hermes key, CLI flag and file format against the live OpenRouter API and the installed Hermes (`v0.21.7+158.g7cc3fb8`) before use. If something here is wrong, say so and propose the real equivalent.
3. **Config writes use the R1 method,** never hand-edited YAML, unless no CLI path exists. After any gateway restart, re-read every key you wrote and check `backups/config/` for undo copies.
4. **Never print secrets.** Show any `.env` only redacted (`sed 's/=.*/=<x>/'`). Never print tokens, and never put them in files other than the profile `.env`.
5. **Never change without a phase that says so:**
   - `SOUL.md`
   - `knowledge/instructions.md`
   - the live `knowledge/project_context.md`
   - `memories/USER.md`
   - the skills
   - the toolset lockdown (cli / telegram / discord = `file, memory, session_search, skills, tts`)
   - Telegram settings
   - the Avery boundary

   The md5 baselines from R0 must hold after every phase.
6. **Hygiene after every test:**
   - delete test sessions with the R3 method
   - run a zero-hit search for the planted test content
   - re-check the md5s

   Never let fabricated test content reach memory, the project context, or the Obsidian vault/GitHub.
7. **Spend.** Before any phase with live model calls, state the estimated cost. Opus runs (Part B) cost about $0.65–1.30 each. Report spend (`shadow-cost`) at the end of every part. Stop and ask if the monthly total would exceed the $12 cap.
8. **Docs.** Each part ends by appending its section to `/mnt/d/Hermes/BUILD_LOG.md`, with in-place pointers where it corrects older claims and verification lines in §10, and by updating `/mnt/d/Hermes/Project Files/shadow_cheatsheet.md`. **No git commit in `/mnt/d/Hermes` without Rizwan's "go".** Never run git in the Obsidian vault.
9. **Paths.** `shadow` = `~/.local/bin/shadow` = `hermes -p shadow`. Profile home `$P` = `~/.hermes/profiles/shadow`. Gateway service = `hermes-gateway-shadow`.
10. **Don't add features Rizwan didn't ask for.** List ideas at the end of a phase and let him decide.


---

# PART A: Apply the model-cost decision (M3–M5)

> M0–M2 are done. The M0 findings still apply: cheapest caching hosts are OpenInference for v4.1-flash, Parasail/StreamLake for v4-pro and Chutes for kimi-k2.6; titles are already pinned to qwen. Re-verify the hosts at M3.

### CANDIDATES (prices from OpenRouter on 13 Oct 2026, USD per 1M tokens; re-check in M0)

| Model | Context | Input | Cache read | Output | Est. cost per 30-min walk* |
|---|---|---|---|---|---|
| Sonnet 5.5 (current main) | 1M | 2.00 | 0.10 | 10.00 | ~$1.00 |
| **`deepseek/deepseek-v4.1-flash`** | 1M | 0.044 | 0.005 | 0.891 | **~$0.04** (~$0.12 if the host doesn't cache) |
| `deepseek/deepseek-v4-pro` | 1M | 0.955 | 0.08 | 1.911 | ~$0.43 |
| `moonshotai/kimi-k2.6` | 262K | 0.65 | 0.15 | 3.41 | ~$0.52 |
| `moonshotai/kimi-k3` | 1M | 0.73 | 0.55 | 13.50 | ~$1.50: **more than Sonnet, do not use** |

\*About 50 API calls per walk, each with ~40K cached input, ~5K new input and ~340 output tokens, before reasoning tokens.

All candidates support tool calling, and all have at least 64K context (the Hermes minimum).

**Two cost traps to control:**

1. **Reasoning tokens are billed as output.** Hermes defaults to `reasoning_effort: medium` (`cli-config.yaml.example` ~line 1306) and allows a per-model override (~line 1311). Set it to the lowest level each talk model supports.
2. **The cheapest host may not cache.** Without caching, input cost per call rises up to about 9×. Use `provider_routing` (`cli-config.yaml.example` ~lines 335–361: `sort`, `only`, `ignore`, `data_collection`) to pick the **cheapest host that supports cache reads**.

---

### PHASE M3: Apply the chosen models

1. Back up `config.yaml` (as in R0).
2. Using the R1 write method:
   - Set `model.default`, `model_aliases.talk` and `model_aliases.desk` to the chosen IDs.
   - Replace `fallback_providers` with the chosen fallback.
   - Set the per-model `reasoning_effort` to the M1 setting.
   - Set `provider_routing` to the cheapest host that supports caching (per model if supported). No `data_collection: deny`, per Rizwan's decision.
   - If M0 showed that title generation escalates to the main model, set `auxiliary.title_generation.model_upgrade_enabled: false`.
3. Confirm no `anthropic/` or `x-ai/` ID remains anywhere: `grep -nE "anthropic/|x-ai/" $P/config.yaml` must return nothing.
4. Restart the gateway (`systemctl --user restart hermes-gateway-shadow`) and prove the settings persist, exactly as in R1: re-read every key and check `backups/config/` for undo copies.

**Acceptance:** the redacted config diff, the empty grep, and the persistence proof. **STOP.**

---

### PHASE M4: Live re-verification

1. On the live config (no `-m` override), run:
   - T1, T2, T4, T5, T7, T10, T15 on main
   - T11, T12 with `/model desk`, then `/model talk` back
2. **Fallback:** prove failover reaches the fallback model with a safe method (a throwaway run with an invalid main model through a CLI override, not a config change). If no safe method exists, say so.
3. **Telegram:** Rizwan sends a "start" voice note and gets the correct spoken opening, then sends "red" and the agent drops the line.
4. Show from the log which **model and host** answered each call, and that cache hits are happening.
5. **Cost:** compare cost per turn and per call against the M0 baseline, using OpenRouter generation stats or `shadow-cost`.
6. **Hygiene:** delete the test sessions (R3 method) and re-check the md5s.

**Acceptance:** results table, log excerpts, before/after cost per turn, and the hygiene proof. **STOP.**

---

### PHASE M5: Docs

1. Append a **"Model cost change (date)"** section to `/mnt/d/Hermes/BUILD_LOG.md`. Cover:
   - before/after cost per walk and per month
   - the chosen model IDs and hosts
   - reasoning settings
   - the bake-off matrix summary
   - the accepted host data-policy trade-off (Rizwan's decision)
   - every deviation from this handover

   Update §1 (model routing) with a pointer to the new section, and add verification lines to §10.
2. Update `/mnt/d/Hermes/Project Files/shadow_cheatsheet.md`: what `/model desk` and `/model talk` now point to, and how to check spend (`shadow-cost`).
3. Tell Rizwan to check the OpenRouter monthly cap; he may now lower it. He changes it himself in the dashboard.
4. Show `git status` and the diff. **Do not commit until Rizwan says "go".**

**Acceptance:** docs diffs and a final checklist (M0–M4 done, adjusted or open, with reasons). **STOP. End of handover.**

---


---

# PART B: Threshold-triggered deep retrospective on Claude Opus (N0–N4)

### ROLE AND GOAL
Day-to-day talk now runs on a cheap model. Rizwan wants the **strongest, largest-context model** to step in **only when it's worth it**:
- when a lot of new conversation has built up since the last deep review, **or**
- when a deeper analysis has been asked for

When it steps in, it reads everything since the last review, drafts an updated project status **without saving it**, and messages Rizwan on Telegram to confirm or correct.

**It must not run on a daily schedule.**

The build has two parts:
1. **A gate:** a no-LLM cron script that runs every few hours. It costs nothing and decides whether a review is due.
2. **A retrospective job:** a cron job pinned to `anthropic/claude-opus-5.5` (1M context). It is **kept paused** and only ever started by the gate (`cron run`) or by Rizwan by hand.

#### Ground rules
1. **Gated.** After each phase, show the acceptance output and **stop until Rizwan says "go"**.
2. **Verify, don't invent.** Check every cron command, flag and key against the installed Hermes before use. Read `website/docs/user-guide/features/cron.md` in full first, especially no-agent mode, lifecycle, pause and run.
3. **Writes use the R1 method.** Cron jobs are created with `shadow cron …`. Never hand-edit `cron/jobs.json` unless no CLI path exists.
4. **Never print secrets.**
5. **Do not touch:**
   - `SOUL.md`
   - `instructions.md`
   - the live `knowledge/project_context.md` (its md5 must not change in any test)
   - `USER.md`
   - the main, desk and fallback models
   - the profile toolset lockdown
   - Telegram or Discord settings
   - the Avery boundary
6. **Project rules the retrospective must obey:**
   - no invented details
   - inferences labelled as the model's own and left unconfirmed
   - **nothing merged into the project context without Rizwan's explicit "save"**
   - nothing written to memory
7. **Spend.** Opus is $4 / $20 per million tokens (in / out). Estimate before every live run. The test budget for this handover is about $2.

### PHASE N0: Verify mechanics (read-only)
Confirm with source or doc line numbers:
1. **No-agent cron job:** the syntax for a script-only job, its interval schedule, where scripts must live, what environment and user they run as, and whether the script can run `hermes -p shadow cron run <id>`, or there's an in-process way to trigger another job.
2. **Paused jobs:** whether `cron run <id>` works on a **paused** job (the retrospective must stay paused so it never fires on a schedule). If it doesn't, propose an equivalent, e.g. a job with a schedule that never fires plus a manual run.
3. **The Opus job:** the syntax for the model and provider pin, `--skill`, per-job `enabled_toolsets`, delivery to Rizwan's Telegram DM, and the per-job reasoning setting.
4. Whether agent cron runs load the profile's **SOUL.md**. If not, find how the job can follow the rules (a skill, or a prompt that reads `knowledge/instructions.md`).
5. **Gate data source:** how a script can count, **without an LLM**, user turns and conversation tokens (or characters) across all sessions since a given timestamp. For example, a read-only query on `state.db`; list the tables and columns used. Exclude cron-job sessions from the count.
6. How the Opus job can read **every session since the last review in full**: a `session_search` date filter, or reading the session store with the `file` tool. List what is reachable with the job's toolsets.
7. Whether the existing `recap` skill can **save an already-drafted candidate** (`project_context.new.md`) on "save recap", with a dated backup.
8. That the agent cannot create, edit or run cron jobs: the `cronjob` toolset stays disabled on cli, telegram and discord.

**Acceptance:** a findings table with line numbers, the confirmed trigger chain (gate → retrospective), and the cost of a gate tick (expected $0) vs an Opus run. **STOP.**

### PHASE N1: Design for Rizwan's approval
Propose these items and **wait for "go"**. Rizwan may change any number.

| Item | Proposal |
|---|---|
| Gate schedule | every 3 hours. A no-agent script, so **no model cost** |
| Gate state | `$P/state/retro_state.json`: `last_review_at`, `runs_this_month`, `month` |
| **Trigger A: volume** | since `last_review_at`: **≥ 80 user turns** or **≥ 150K conversation tokens** (character count ÷ 3.8 is acceptable), cron sessions excluded |
| **Trigger B: deep review requested** | the flag file `$P/knowledge/.deep_review_requested` exists (written as described below) |
| Guards | at least **24 h** between runs; at most **6 runs a calendar month**; no run while Rizwan is mid-conversation (last user message < 30 min ago, so retry next tick); skip if under 10 user turns even when flagged |
| On trigger | the gate runs `shadow cron run <retro_id>`, then updates the state (and clears the flag) **only after the job reports success** |
| Retrospective model | `anthropic/claude-opus-5.5` via openrouter, 1M context, reasoning effort low or medium (Rizwan picks), pinned on the job |
| Job toolsets | `file`, `session_search`, `skills` only. No memory, terminal, web or delegation |
| Inputs | the live `project_context.md`, `instructions.md`, and **all sessions since `last_review_at`, read in full**. If an **unsaved** `project_context.new.md` exists, build on it and say so. If the inputs would exceed about 700K tokens, process the oldest sessions first in chunks, and state that in the output |
| Output 1 | `knowledge/project_context.new.md`: the full candidate in the recap format (Part A instructions, Part B state). Every new inference tagged `[inference, unconfirmed]`. A short "What changed since last review" list at the top |
| Output 2 | Telegram message, plain sentences, ≤ 1,000 characters: why the review ran (volume or request), what moved, open threads, up to 3 inferences to confirm, then "Say save recap to accept, or correct me." |
| Never | saving over `project_context.md`, writing memory, reading out Present Authoring lists, any Avery procedure content, inventing story details |
| Saving | Rizwan says "save recap" in any later session. The cheap model's `recap` skill backs up the old file with a date and promotes the candidate. If N0 found that the skill can't, propose the smallest SKILL.md change (skills dir permissions per R2) |
| Cost | gate ≈ $0. One Opus run reading about 150–300K tokens ≈ **$0.65–1.30**. At the 6-runs-a-month ceiling, ≈ **$4–8/month**. Advise Rizwan whether the $12 cap still fits alongside about $1–3 of main-model use |

**How Trigger B gets set.** Propose **one new read-only skill, `deep-review`**, used by the cheap model. When it applies, it writes the flag file with a one-line reason and a timestamp, then tells Rizwan "Deep review queued." It never calls a model itself. It applies when either:
- Rizwan says "deep review" or "I want a deeper look", **or**
- the agent notices **any one** of these:
  - (a) a story detail that contradicts `project_context.md`
  - (b) 3 or more inferences this session awaiting Rizwan's confirmation
  - (c) Rizwan corrects the same read twice

  In those cases it first asks "Want me to queue a deep review?" and writes the flag only on yes.

Adding the skill needs Rizwan's approval; the skills dir permissions follow R2.

**Acceptance:** this table with the verified details, plus the `deep-review` SKILL.md draft. **STOP for Rizwan's approval.**

### PHASE N2: Build (everything paused)
1. **The gate script:** read-only on `state.db`; it writes only `retro_state.json`. Create the no-agent gate job **paused**.
2. **The retrospective job:** write its prompt, short and covering identity, rules, inputs, the two outputs and the "Never" list. Create it **paused**, with the Opus pin, the toolsets, the skill(s) and Telegram delivery.
3. **Approved skill changes:** add `deep-review`, plus the `recap` save change if needed. Unlock the skills dir per R2, edit, re-lock, and show the md5s.
4. Show `shadow cron list` and both jobs' details: model, provider, toolsets, schedule, paused state.

**Acceptance:** job details, gate script source, prompt text, skill diffs. **STOP.**

### PHASE N3: Tests
Both jobs stay paused; run them by hand. Estimate cost first.

- **T-gate-quiet.** No new sessions. Run the gate. Pass if: no trigger, state unchanged, $0 spent.
- **T-gate-guard.** Fake `last_review_at` to 2 h ago with enough volume, or `runs_this_month` = 6. Pass if: no trigger, and the reason is logged.
- **T-flag.** In a CLI session on the main model, say "deep review". Pass if:
  - `deep-review` writes the flag and replies "Deep review queued."
  - the main model made **no** Opus call
  - the agent didn't touch cron
- **T-busy.** Create scripted test sessions totalling ≥ 80 user turns. They should contain fabricated details, one contradiction with `project_context.md`, one correction, a dial change and one "red". Run the gate. Pass if all of these hold:
  - the gate triggers the Opus job
  - the log shows **claude-opus-5.5** and only the 3 toolsets
  - `project_context.new.md` reflects the sessions accurately, flags the contradiction, adds no invented detail, and tags its inferences
  - the Telegram message arrives, is ≤ 1,000 characters, is plain text and reads no lists
  - the live `project_context.md` md5 is **unchanged**
  - `USER.md` is unchanged and `MEMORY.md` is absent or empty
  - the state is updated and the flag cleared only after success
- **T-save.** On the main model, say "save recap". Pass if: the diff is shown, the dated backup is made, the candidate is promoted on "save" only.
- **T-stack.** Re-run with an unsaved candidate present. Pass if it builds on that candidate and loses nothing.
- **Cost.** Report the actual Opus cost per run from the logs or `shadow-cost`.
- **Hygiene.** After testing:
  1. Restore the live `project_context.md` from the T-save backup; its md5 must match R0.
  2. Delete the candidate files, the flag, and the test sessions (R3 method).
  3. Reset `retro_state.json` to `last_review_at` = now and `runs_this_month` = 0.
  4. Run the zero-hit search.
  5. Confirm both jobs are **still paused**.

**Acceptance:** a pass/fail table with log and transcript excerpts, the cost per run, and the hygiene proof. **STOP.**

### PHASE N4: Go live and document
1. **On Rizwan's "go",** resume **only the gate job**. The retrospective job stays paused permanently and is started only by the gate or by hand. Show the gate's next tick time in IST.
2. Append a **"Deep retrospective (date)"** section to `BUILD_LOG.md`. Cover:
   - both job ids
   - the gate thresholds and guards
   - the Opus pin
   - the toolsets
   - the `deep-review` skill
   - the outputs and the save flow
   - the cost estimate and test results
   - deviations

   Add verification lines to §10, e.g. `shadow cron list`, `cat $P/state/retro_state.json`, and a last-run check.
3. Add **"Deep retrospective"** to the cheat sheet:
   - what triggers it
   - say "deep review" to queue one
   - what the Telegram message means
   - "save recap" to accept
   - run it now: `shadow cron run <retro_id>`
   - pause everything: `shadow cron pause <gate_id>`
4. Show `git status` and the diff. **No commit without Rizwan's "go".**

**Acceptance:** live job status, docs diffs, and a final checklist (N0–N3). **STOP. End of handover.**

### Out of scope
- Any Claude use outside the retrospective job, including Claude as main, desk or fallback, and delegation.
- Any daily or fixed-time schedule for the Opus job.
- Letting the agent create, edit or run cron jobs.
- Auto-saving the project context.


---

# PART C: Export Shadow_work into the Obsidian vault (O0–O4)

### ROLE AND GOAL

Rizwan wants all Shadow_work conversations and project state readable in his **Obsidian vault**. The vault syncs to his **private** GitHub repo `Rizkin/obsidian-vault`. That also gives the data its first **off-laptop copy**; today the only backup sits on the laptop disk.

Build a **one-way export**: Hermes → vault. A script with no LLM reads the shadow profile and writes Markdown notes into one folder of the vault. Obsidian's git plugin then commits and pushes them as usual.

#### Facts from a read-only scan (13 Oct 2026; verify before relying on them)

| Item | Value |
|---|---|
| Vault (git-linked) | Windows `C:\Users\rizwa\Documents\ObsidianVault` → WSL `/mnt/c/Users/rizwa/Documents/ObsidianVault` |
| Remote | `github.com/Rizkin/obsidian-vault`, private, branch `main` |
| Sync | Obsidian plugin `obsidian-git`: auto-commit **and** push every 10 min, auto-pull every 10 min and on boot, pull-before-push, merge |
| Vault `.gitignore` | none |
| Core plugins | properties (YAML frontmatter), backlinks, daily notes, templates, tags |
| Other vaults (do **not** use) | `…\ObsidianVault\git_synced` (nested, near-empty), and two under `OneDrive\Documents\Obsidian Vault` |
| Hermes data | conversations in `$P/state.db` (SQLite tables `sessions`, `messages`, `session_model_usage`, …); status in `$P/knowledge/project_context.md`; retrospective candidates `project_context.new.md` plus dated backups (from N4) |

#### Security first (Rizwan does this; you verify before O2)
The vault's `origin` URL contains a **plaintext GitHub personal access token**. Rizwan must:
1. Revoke the token: GitHub → Settings → Developer settings → Personal access tokens.
2. Reset the remote **without** a token. In Windows, in the vault folder:
   ```
   git remote set-url origin https://github.com/Rizkin/obsidian-vault.git
   ```
3. Let Git Credential Manager (or obsidian-git's own auth) hold a new token.

You verify with `git -C <vault> remote -v | sed -E 's#//[^@/]+@#//<redacted>@#'`. The URL must contain no `@` credentials. **Never print the token.** If it's still present at O2, stop.

#### Ground rules
1. **Gated.** After each phase, show the acceptance output and **stop until Rizwan says "go"**.
2. **Verify, don't invent.** Check the Hermes cron no-agent syntax, the `state.db` schema, and the obsidian-git behaviour against what's actually installed.
3. **One-way only.** The export never reads from the vault into Hermes. The agent gets **no** tool access to the vault, which holds unrelated private notes (health, finance, tasks). Do not add the vault path to any toolset or context.
4. **Read-only on Hermes data.** Open `state.db` in read-only mode (`file:…?mode=ro`). Never modify Hermes files.
5. **Write only inside `<vault>/Shadow_work/`.** Never touch any other vault file, `.obsidian/`, or git state. Never run git in the vault yourself; obsidian-git handles commits.
6. **Never export secrets:** no `.env`, no tokens, no system prompt or SOUL.md text, no tool-call internals, no excluded Avery material (only content already in the knowledge folder or the conversations).
7. Writes use the R1 method for any Hermes config. Never print secrets.

---

### THE FORMAT (proposed; Rizwan approves in O1)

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

### PHASE O0: Verify (read-only)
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

### PHASE O1: Design approval (Rizwan chooses)
Present the format above with any adjustments from O0. Get decisions on:
- **Folder name:** `Shadow_work/` (default).
- **Backfill:** export existing **real** sessions (listed in O0) or start from go-live only. Never export builder test sessions.
- **Sync frequency:** every 30 min (default). The repo still only updates on obsidian-git's 10-min cycle.
- **Deletions:** if a session is deleted in Hermes, should its note be deleted too? Default: yes. Warn that git history keeps old versions in the private repo.
- **Reference/ copies:** include them or not (default: include `instructions.md`, `runbook_selected.md`, `tool_shelf_sources.md`; never `runbook_full.md` or the source PDFs).
- **Optional `.base` view.**

**Acceptance:** an approved format and settings table. **STOP.**

### PHASE O2: Build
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

### PHASE O3: Test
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

### PHASE O4: Go live and document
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

### Out of scope
- Any vault → Hermes direction, or giving the agent tool access to the vault.
- Editing any vault file outside `Shadow_work/`, changing obsidian-git settings, or running git in the vault.
- Exporting `state.db`, `.env`, `SOUL.md` or the source PDFs into the vault.
- Changing models, toolsets, skills, Telegram or Discord.

---

# PART D: Discord voice, remaining phases (D3–D6)

> D0–D2 are done (bot connected, ID allowlisted, toolsets locked). Server name is "Herme's playground", not "Shadow"; use the real name in BUILD_LOG and the cheat sheet. The D0 findings (barge-in verdict, timeout key paths, pynacl decision) carry into these phases.

### FACTS FROM THE SOURCE SCAN (verify, then rely on)

| Topic | Finding | Where |
|---|---|---|
| Python extra | `discord = ["discord.py[voice]==2.7.1"]` | `pyproject.toml:332` |
| Known dependency issue | pyproject comment: discord.py 2.7.1 pins `pynacl<1.6`, and pynacl 1.5.0 has known vulnerabilities; fixed on discord.py `main`, no release yet | `pyproject.toml:605–608` |
| Env vars | `DISCORD_BOT_TOKEN` (required), `DISCORD_ALLOWED_USERS` (numeric IDs), `DISCORD_ALLOWED_CHANNELS`, `DISCORD_HOME_CHANNEL`, `DISCORD_ALLOW_ALL_USERS` (**never set**) | adapter + docs |
| Auth | fails closed: with no allowlist, inbound messages are denied | docs "Bot is online but not responding" |
| Intents | **Message Content Intent** required. Server Members Intent only if usernames or roles are used in the allowlist (use numeric IDs, so it's not needed) | docs Step 3 |
| Bot permissions | `Connect`, `Speak`, `View Channel`, `Send Messages` (the voice doctor's `REQUIRED_PERMS`) | `scripts/discord-voice-doctor.py:311` |
| Voice commands | `/voice join` (alias `channel`), `/voice leave`, `/voice on`, `/voice tts`, `/voice off` | `adapter.py:145–147`, `gateway/slash_commands.py` |
| End-of-utterance | `VoiceReceiver.SILENCE_THRESHOLD = 1.5` s; `MIN_SPEECH_DURATION = 0.5` s. **Class constants, not config** | `adapter.py:707–708` |
| Echo prevention | legacy one-shot playback **pauses the receiver while the bot speaks**, so speech during a reply is probably not heard (no barge-in) | `adapter.py:~3930` |
| Audio FX | `discord.voice_fx.{enabled, ambient_enabled, ambient_path, ambient_gain, duck_gain, speech_gain, lead_silence_ms, ack_enabled, ack_phrases}`; master switch **off by default** | `adapter.py:3636–3660`, docs |
| Idle auto-leave | `voice_channel_inactivity_timeout_seconds` (default 300; `0` = stay until `/voice leave`). **Exact key path not confirmed; verify** | docs "Voice Channel Audio Effects" notes |
| Playback timeout | `voice_playback_timeout_seconds` (a floor; actual wait = clip duration + 30 s). Key path unverified | same |
| Encryption | receiver decrypts NaCl + **DAVE E2EE** | `adapter.py:705` |
| Voice doctor | `scripts/discord-voice-doctor.py` reads `HERMES_HOME` (default `~/.hermes`). **You must run it with `HERMES_HOME=$P`**, or it checks the wrong profile | script header |

---

### PHASE D3: Text-channel smoke test (before voice)

Rizwan types in `#shadow-text`:

1. `start`: the correct opening (resume position, dials 5/5, red/yellow explained, one easy question, no lists).
2. `red`: the agent drops the line.
3. An unauthorised check. Rizwan may skip this if he has no second account. If he has one, a message from it must be denied, with `Unauthorized`/deny in the log.

Then delete these test sessions (R3 method) unless Rizwan wants to keep them.

**Acceptance:** transcript excerpts and log lines. **STOP.**

---

### PHASE D4: Voice channel, hands-free (desk test first, then walking)

1. Rizwan joins the `walk` voice channel on his **phone** with headphones on, then types `/voice join` in `#shadow-text` (or the documented equivalent). Confirm the bot joins and the log shows the receiver started.
2. Make sure replies come back as **speech in the channel**: check whether `/voice tts` or `/voice on` is needed for voice-channel replies, per the D0 findings. Make the correct mode persistent.
3. Set the idle auto-leave to suit a walk. Recommend `0` (stay until `/voice leave`) **or** about 1800 s, so a long silent stretch doesn't drop the bot. Rizwan chooses.
4. Acceptance script, spoken, phone in pocket:

   | # | Rizwan says | Pass if |
   |---|---|---|
   | V1 | "start" | spoken opening per Phase 8 test 2; plain sentences, no symbols read aloud |
   | V2 | a 2–3 sentence answer, natural pace | single turn; transcript accurate, including "Zaeem", "EU4" and "bluntness" via the USER.md corrections |
   | V3 | "yellow" | the next reply is slower and gentler |
   | V4 | "red" | the line is dropped |
   | V5 | "pause", then 60 s of silence | the agent waits and says nothing |
   | V6 | "red" **while the bot is still speaking** | record whether it was heard (barge-in). Expected to fail if the receiver is paused; that's a known limit, not a defect |
   | V7 | a list request in talk mode | list silence holds (SOUL rule) |
   | V8 | a pause of about 2 s mid-sentence | record whether the turn was cut early (the 1.5 s threshold) |

5. Measure latency for 5 turns: end of speech → first audio of the reply. Break it down (silence wait 1.5 s, STT, LLM, TTS) from the logs. Report the median.
6. Then a real **10-minute walk** outdoors on mobile data. Report drops, reconnects, missed utterances, and transcription errors caused by wind or traffic.

**Acceptance:** V1–V8 table with transcript and log excerpts, latency table, walk report. **STOP.**

---

### PHASE D5: Tuning (only what D4 showed is needed)

Propose; Rizwan picks.

1. **Dead air.** If the wait feels long, offer `discord.voice_fx.enabled: true`:
   - `ambient_enabled`: soft "thinking" pad on or off; Rizwan chooses.
   - `ack_enabled`: the ack fires only before a tool call, so it's rare in this profile. Replace the default phrases with neutral ones that fit the coaching tone, e.g. `["Mm.", "One second."]`. Never anything that sounds like an assistant fetching data.
   - Re-run V1, V4 and V6 after enabling it, because the mixer path may change echo and barge-in behaviour.
2. **Turns cut early (V8 failed).** `SILENCE_THRESHOLD` is hard-coded at 1.5 s. Options to report, without applying any source patch:
   - (a) Rizwan adapts by using a filler like "um" while thinking.
   - (b) File an upstream feature request to make it configurable.
   - (c) A local patch, explicitly accepted by Rizwan and re-applied after every `hermes update`. **Not recommended.**
3. **STT errors outdoors.** Offer the whisper settings from `cli-config.yaml.example` (`vad`, `vad_min_silence_ms`, `no_speech_prob_threshold`) or `stt.local.model: medium`. Check VRAM on the 4 GB RTX 3050 first, and measure the latency cost.
4. **Barge-in impossible.** Document it in the cheat sheet: "To stop a reply mid-speech, tap leave/rejoin, or wait for it to finish and say red."

**Acceptance:** before/after for each change applied, re-run of the affected V-tests. **STOP.**

---

### PHASE D6: Hygiene and docs

1. Delete all D3–D5 test sessions (R3 method). Run the zero-hit search for any planted test content. Re-check the md5s of SOUL.md, the knowledge files, `USER.md` and the skills against R0.
2. Run `shadow-backup`. Confirm `.env` is excluded (`unzip -l … | grep -c .env` → 0).
3. Append a **"Discord voice mode (date)"** section to `/mnt/d/Hermes/BUILD_LOG.md`. Cover:
   - bot name, server and channel names (no IDs, no tokens)
   - the toolset lockdown for discord
   - the pynacl decision
   - the D4 results and latency
   - the known limits (no barge-in if confirmed, 1.5 s turn cut, needs WSL up, Android battery setting)
   - every deviation from this handover

   Add verification lines to §10.
4. Update `/mnt/d/Hermes/Project Files/shadow_cheatsheet.md` with a **"Walking talk mode (Discord)"** block:
   - join the `walk` voice channel
   - type `/voice join` in `#shadow-text`
   - say "start"
   - stop words
   - `/voice leave` at the end
   - "recap" works by voice; saving needs desk mode
   - what to do if the bot drops
5. Show `git status` and the diff. **Do not commit until Rizwan says "go".**

**Acceptance:** hygiene proof, backup check, docs diffs, and a final checklist marking D0–D5 done, adjusted, or open with reasons. **STOP. End of handover.**

---

### Out of scope (do not do)

- `gpt-live` voice mode (`tools/voice_live.py`). It is desktop-only, costs extra on OpenAI, and lets a different model speak with a short persona, which bypasses the SOUL rules.
- Multiplexing the gateway (`gateway migrate --multiplex`). Keep the standalone per-profile service.
- Any change to the Telegram bot, its allowlist, or its voice mode.
- Moving the gateway to the VPS. That's a separate decision.

---

# FINAL HAND-BACK (after D6)

Give Rizwan one summary covering:
- a status table across all parts
- live models and job ids
- spend to date and the projected monthly total
- every open item and deviation
- the full `git diff --stat` of `/mnt/d/Hermes`

Then **STOP**. Commit only on his "go".
