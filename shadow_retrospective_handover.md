# HANDOVER: Threshold-triggered deep retrospective on Claude Opus (for ZCode / Z.ai builder)

> Paste everything below the line into the builder agent running in WSL.
> **Prerequisite:** model-cost phases M3–M5 are done; main = DeepSeek V4.1 Flash. Run this **before** Discord D3. If M5 isn't done, stop and say so.

## ROLE AND GOAL
Day-to-day talk now runs on a cheap model. Rizwan wants the **strongest, largest-context model** to step in **only when it's worth it**:
- when a lot of new conversation has built up since the last deep review, **or**
- when a deeper analysis has been asked for

When it steps in, it reads everything since the last review, drafts an updated project status **without saving it**, and messages Rizwan on Telegram to confirm or correct.

**It must not run on a daily schedule.**

The build has two parts:
1. **A gate:** a no-LLM cron script that runs every few hours. It costs nothing and decides whether a review is due.
2. **A retrospective job:** a cron job pinned to `anthropic/claude-opus-5.5` (1M context). It is **kept paused** and only ever started by the gate (`cron run`) or by Rizwan by hand.

### Ground rules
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

## PHASE N0: Verify mechanics (read-only)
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

## PHASE N1: Design for Rizwan's approval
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

## PHASE N2: Build (everything paused)
1. **The gate script:** read-only on `state.db`; it writes only `retro_state.json`. Create the no-agent gate job **paused**.
2. **The retrospective job:** write its prompt, short and covering identity, rules, inputs, the two outputs and the "Never" list. Create it **paused**, with the Opus pin, the toolsets, the skill(s) and Telegram delivery.
3. **Approved skill changes:** add `deep-review`, plus the `recap` save change if needed. Unlock the skills dir per R2, edit, re-lock, and show the md5s.
4. Show `shadow cron list` and both jobs' details: model, provider, toolsets, schedule, paused state.

**Acceptance:** job details, gate script source, prompt text, skill diffs. **STOP.**

## PHASE N3: Tests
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

## PHASE N4: Go live and document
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

## Out of scope
- Any Claude use outside the retrospective job, including Claude as main, desk or fallback, and delegation.
- Any daily or fixed-time schedule for the Opus job.
- Letting the agent create, edit or run cron jobs.
- Auto-saving the project context.

