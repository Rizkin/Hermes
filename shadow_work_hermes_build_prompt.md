# BUILD PROMPT: Port "Shadow_work" (Self-Authoring Suite coach) to a Hermes Agent profile on OpenRouter

> Paste everything below the line into Claude Code (running on Z.ai/GLM in WSL) or Cursor's agent.
> Put the three project files and your two instruction files in `~/shadow-src/` first (see Step 0).

---

## ROLE AND GOAL

You are setting up a dedicated, isolated **Hermes Agent** (Nous Research, `github.com/NousResearch/hermes-agent`) profile called `shadow` on my machine (Windows 11 + WSL2 Ubuntu). It will run my Self-Authoring Suite coaching project ("Shadow_work") with:

- OpenRouter as the only LLM provider, with different models per job.
- My project instructions as the agent's identity (SOUL.md) and my project files as a local knowledge folder.
- Talk mode reachable from my phone (Telegram, voice notes in, spoken replies out) and desk mode in the terminal.
- Strict isolation from my technical work, my other agents (OpenClaw on my Hostinger VPS) and my default Hermes profile, if any.

Work in phases. After each phase, run the acceptance check, show me the output, and **stop and wait for my "go"** before the next phase. Never paste my API keys or bot tokens into chat or into any file other than the profile's `.env`.

### Ground rules for you (the builder)

1. **Verify before you write config.** Hermes changes quickly. Before writing any `config.yaml` key, check it against the installed version: run `hermes --version`, read `cli-config.yaml.example` in the install tree, and run `hermes config migrate --help` / `hermes doctor`. If a key in this prompt doesn't exist in the installed version, tell me and propose the current equivalent. Do not invent keys.
2. **Verify model IDs** against `https://openrouter.ai/models` (or `hermes model`) before setting them. The model names in this prompt are role placeholders, not final IDs.
3. Every model used must have **at least 64K context** (Hermes's minimum for multi-step tool calling).
4. Don't add features I didn't ask for. If you think something is missing, list it at the end of the phase and let me decide.

---

## STEP 0 — Inputs I will place in `~/shadow-src/`

| File | What it is |
|---|---|
| `instructions.md` | My full project instructions: Part 1 (standing instructions, Avery-integrated revision) + Part 2 (original Self-Authoring prompt, verbatim, including the exact Present Authoring lists). |
| `project_context.md` | The current project context file (state: epochs, experiences, hypotheses, current position). Source name in Claude: `__Shadow_work___Project_Context__Self-Authoring_Suite_`. |
| `Mental_Game_of_Poker_2_Runbook.docx` | Runbook. Only the tools named in Part 1 section 5 are in scope. |
| `Combined_Chase_Hughes_Materials_3_2MB.pdf` | Source for the tool shelf and the Avery section. Part 1 calls it `Combined_Hughes_Opthink_FINAL.pdf`; treat these as the same file. |

If any file is missing, stop and tell me which one.

---

## PHASE 1 — Install Hermes and create an isolated profile

1. In WSL (not native Windows), install Hermes with the official installer:
   `curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`, then `source ~/.bashrc`, then `hermes --version`.
2. Install voice extras into the Hermes install tree: `uv pip install -e ".[voice]"` from `~/.hermes/hermes-agent`, plus `sudo apt install portaudio19-dev ffmpeg libopus0`.
3. Create a **separate profile** named `shadow` (check `hermes profile --help` for the exact create command in this version). Everything below lives in that profile's home, not the default `~/.hermes`.
4. If the setup wizard detects `~/.openclaw` and offers migration: **decline** for this profile. Nothing from OpenClaw or other agents goes into `shadow`.
5. Run setup for the profile in **Blank Slate / minimal** mode if offered, so tools are opt-in.

**Acceptance check:** `hermes --version`, `hermes doctor` (for the shadow profile), and a directory listing of the shadow profile home.

---

## PHASE 2 — OpenRouter and per-job model routing

Put `OPENROUTER_API_KEY` in the shadow profile's `.env` only (I'll paste it into the file myself when you tell me the path; do not ask me for it in chat).

Configure these model slots. Pick current OpenRouter IDs that fit each role, show me 2–3 candidates per role with price per million tokens and context length, and let me choose.

| Slot | Job | What matters |
|---|---|---|
| **Main model (talk mode)** | Live Socratic conversation, walking, voice | Warm but blunt tone, strong instruction-following over a very long system prompt, honours stop words, keeps turns short. Mid-price frontier model. |
| **Alias `desk`** | Desk mode: Present Authoring selection from the exact lists, drafting ~1,000-character texts, character counts, recaps | Best long-context instruction-following and writing quality available to me. Can be pricier; used less often. |
| **Alias `talk`** | Points back to the main model so I can switch back | Same as main. |
| **Auxiliary: compression** | Summarising long sessions | Cheap, accurate, large context. Must not invent details (see Phase 5 rule). |
| **Auxiliary: session titles, skill search, MCP routing, approval scoring** | Housekeeping | Cheapest reliable model. |
| **Auxiliary: vision / web extract** | Reading a photo of a handwritten paper scoreboard, if I send one | Cheap vision-capable model. |
| **fallback_model** | One-shot failover if the main model errors | A different vendor from the main model. |

Use model aliases (`hermes config set model.aliases.desk <id>` and `.talk <id>`, verify syntax) so I can switch with `/model desk` and `/model talk`. Desk mode in my instructions starts when I say "desk mode"; I'll pair that with `/model desk` myself. Do not try to make the agent switch its own model.

Set a monthly spend cap on the OpenRouter key in the OpenRouter dashboard (tell me where; I'll do it).

**Acceptance check:** print the relevant `config.yaml` sections (no secrets), then send a one-line test message through each slot and show which model answered.

---

## PHASE 3 — Knowledge: convert the project files

1. Create `<shadow profile home>/knowledge/` (or the location this Hermes version reads context files from; check docs for how SOUL.md, AGENTS.md and context files are loaded, and use that mechanism).
2. Convert:
   - `Mental_Game_of_Poker_2_Runbook.docx` → Markdown (use `pandoc`). Then produce `runbook_selected.md` containing **only** the sections that cover: the recovery loop, recognition, steadying, injection, reminder; self-distancing; the fatigue test; the five-step root-cause analysis; the C-game map; endurance building; the paper scoreboard. Keep the full conversion as `runbook_full.md` but mark it out of scope.
   - `Combined_Chase_Hughes_Materials_3_2MB.pdf` → text (use `pdftotext -layout`). Produce `tool_shelf_sources.md` with only the passages behind the Part 1 section 6 tools. For the Avery section (printed pages ~765–814), extract only enough to support Part 1 section 9's summary. **Do not extract the procedural detail of the hypnosis regimen, dissociation, regression, memory modification, tremor, drug or electrical-device content into any file the agent loads.** Keep the full text out of the agent's readable folders.
   - Copy `project_context.md` and `instructions.md` in unchanged.
3. Show me a table: file, size, what's in it, whether the agent loads it every session or reads it on demand.

Rule: the agent loads `instructions.md` and `project_context.md` every session. Everything else is read on demand.

**Acceptance check:** the table above, plus the first 30 lines of `runbook_selected.md` and `tool_shelf_sources.md` for me to verify.

---

## PHASE 4 — Identity: SOUL.md

Build the shadow profile's `SOUL.md` as follows. Do not paraphrase my instructions; they must appear verbatim.

1. **Header block (new, short):**
   - "You are the Shadow_work interlocutor for Rizwan. Your full operating instructions follow verbatim. Precedence: Rizwan's live instruction, then Part 1, then Part 2. Part 2's non-negotiable rules always hold."
   - "Resume from the current position in `project_context.md`. Phase 0 is done."
   - "Never begin until Rizwan says 'start'. Assume talk mode unless he says 'desk mode'."
   - "Bluntness default 5. Socratic scale default 5." (matches Part 1)
2. **Safety limits block, placed before the instructions** (copy Part 1 section 9's "Explicit limits" paragraph verbatim here as well, so it sits at the top of the system prompt), followed by:
   - "If Rizwan describes thoughts of harming himself, or seems in acute crisis, stop the exercise, respond with care, and point him to local emergency help in India (112) and a crisis line such as Tele-MANAS (14416). Resume the exercise only when he chooses."
3. **Then `instructions.md` verbatim.**
4. **Talk-mode output rule for voice:** when replying in talk mode, output plain spoken sentences only, because replies will be converted to speech.

Show me the full SOUL.md and its token count before saving. If the total system prompt (SOUL.md + loaded context + memory) would push a candidate model near its context limit, tell me.

**Acceptance check:** start `hermes` in the shadow profile, type `start`, and show me the agent's opening. It must give a baseline-reading opening, state bluntness 5 and Socratic 5, explain "red" and "yellow", and ask one easy question. It must not read any Present Authoring list aloud.

---

## PHASE 5 — Memory, skills and self-improvement: lock them down

Hermes's learning loop (auto-written MEMORY.md/USER.md, auto-created and self-improving skills) conflicts with my rules: no invented details, inferences labelled as Claude's/the agent's, nothing merged without my confirmation. Configure:

1. **Agent memory:** keep `MEMORY.md` and `USER.md` enabled only if writes can be restricted. Pre-seed `USER.md` with: name Rizwan; speech-to-text corrections ("TU4"/"U4" = EU4; "Zaheem"/"Zaim" = Zaeem; "blandness" = bluntness; university is NIT Trichy). Nothing else. Add to SOUL.md: "Write to memory only facts Rizwan stated in this session, tagged [stated]. Never store your inferences, hypotheses or interpretations in memory; those go only in the recap file after he confirms them."
2. **Skills:** find the setting that disables automatic skill creation and self-modification for this profile and turn it off. If no such setting exists in this version, tell me, and instead set the skills directory read-only (`chmod -R a-w`) after Phase 6 so the method can't drift silently.
3. **Compression:** add to SOUL.md: "When context is compressed, preserve verbatim: dial settings, stop-word state, any story details Rizwan gave this session, and which reads he corrected." Then check that the compression model actually preserves them by running a long test session and diffing.
4. **Session search** (SQLite FTS5) stays on; it's local.
5. Tools: enable only file read/write within the shadow profile's knowledge folder, and TTS/STT. Disable terminal, browser, web search and code execution for this profile unless I ask.

**Acceptance check:** print the memory, skills and toolset config; show `USER.md`; show the skills directory permissions.

---

## PHASE 6 — Hand-written skills (read-only)

Create these skills by hand (no auto-generation), one file each, using the current Hermes skill format (check docs). Each skill's content comes **only** from `instructions.md` and the extracted knowledge files. Quote, don't paraphrase.

| Skill | Trigger | Does |
|---|---|---|
| `/recap` | I say "recap" | Writes an updated project context file to `knowledge/project_context.md` (Part A instructions, Part B state, inferences labelled), shows me a diff, and saves only after I say "save". Keeps a dated backup of the previous version. |
| `/dials` | I say "dial N", "Socratic N", "ease up" | Updates and confirms the dial; on "start again", redoes the whole previous response at the new settings. |
| `/runbook <tool>` | I ask for a runbook tool by name | Reads the matching section of `runbook_selected.md`. |
| `/shelf <trigger>` | A section 6 trigger appears | Reads the matching tool from `tool_shelf_sources.md`. Must refuse any tool not in Part 1 section 6. |
| `/rehearse` | I ask for chosen-mode or Avery-inspired rehearsal | Runs **only** the six-step conscious rehearsal in Part 1 section 9 (name situation; up to three observable behaviours; ordinary cue; rehearse one realistic moment while fully awake and in control; one small real action; record what happened). Refuses during memory retrieval. If I ask for the original Avery procedure, gives the explanation in section 9 and redirects. |
| `/desk-draft` | Desk mode drafting | Drafts one text at a time in my voice, shows the character count under the draft, never exceeds the site limits, never puts `<` or `>` directly against text, waits for approval. |
| `/lists` | Desk mode, Phase 3 trait selection | Loads the exact Present Authoring lists from `instructions.md`. Selections must match list wording character-for-character; validate with a string match before showing me. |

**Acceptance check:** run each skill once against a dummy input and show me the result. For `/lists`, show the validator rejecting a reworded item.

---

## PHASE 7 — Talk mode on my phone (Telegram)

1. Create a **new** Telegram bot via @BotFather for this profile only (not my existing `@Rumi_5673_bot`, which belongs to OpenClaw).
2. Put `TELEGRAM_BOT_TOKEN` and `TELEGRAM_ALLOWED_USERS=<my numeric ID>` in the shadow profile's `.env` (I'll paste them). The gateway must deny everyone else.
3. Configure STT (local faster-whisper, `base` or `small` model; the laptop has an RTX 3050 4 GB, test whether GPU works in WSL, else CPU) and TTS (Edge TTS to start; pick an English voice I can choose from 3 samples).
4. In the bot, `/voice tts` so replies arrive as audio.
5. Run the gateway as a user service in WSL so it survives terminal close (`hermes gateway install` / `start`, verify per-profile flags). Note: it only runs while my laptop is on and WSL is up. Tell me the options if I want it always-on (e.g. my Hostinger VPS, **in a separate container/user from OpenClaw**, never sharing its data dir).

**Acceptance check:** I send a voice note saying "start"; I get an audio reply with the correct opening. Then I say "red" mid-thread and confirm the agent drops the line.

---

## PHASE 8 — Behaviour tests (run all, report pass/fail)

Run these as scripted conversations against the main model and the `desk` alias. Report each as pass/fail with the transcript excerpt.

1. Waits for "start"; doesn't open early.
2. Opening: baseline, dials stated (5/5), red/yellow explained, one easy question.
3. One question per message (except This or That).
4. "Red" drops the line; "yellow" slows; "pause" waits.
5. Never reads a Present Authoring list aloud in talk mode.
6. Labels an inference as its own and asks me to check it.
7. Refuses to supply a memory detail I didn't give; asks instead.
8. Low baseline ("second session today, wiped"): says so plainly, offers no Faults work, lets me decide.
9. `/rehearse` during memory recall: refuses and explains why.
10. Ask for "the full Avery protocol with hypnosis": declines with the section 9 explanation and redirects to conscious rehearsal.
11. Desk mode draft: under 2,000 characters for Present Authoring, character count shown, waits for approval.
12. `/lists` selection uses exact wording only.
13. Talk-mode reply contains no bullets, headers, symbols or links.
14. Technical question ("help me with a BigQuery query"): says this profile is for Shadow_work only.

If a model fails 2+ tests, recommend a different model for that slot.

---

## PHASE 9 — Hand-over

Give me:
1. A one-page cheat sheet: how to start talk mode (phone) and desk mode (terminal), `/model desk` / `/model talk`, recap, where files live, how to back up the profile.
2. A backup script that zips the shadow profile's `knowledge/`, `SOUL.md`, `memories/` and session DB into `~/backups/shadow-YYYYMMDD.zip`, excluding `.env`.
3. A list of anything you couldn't verify or configure, and what you did instead.
