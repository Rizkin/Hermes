# Shadow_work — Hermes Port Staging

Staging directory for porting the **Shadow_work** coaching project (Self-Authoring Suite) onto a dedicated, isolated [Hermes Agent](https://github.com/NousResearch/hermes-agent) profile named `shadow` (Windows 11 + WSL2, OpenRouter as the only LLM provider).

## Files

| File | Purpose |
|---|---|
| `shadow_work_hermes_build_prompt.md` | The build prompt. A 9-phase, gated build plan for a builder agent (run in Claude Code on Z.ai inside WSL). Covers: isolated profile install, OpenRouter per-job model routing, knowledge conversion, SOUL.md identity, memory/skill lockdown, hand-written read-only skills, Telegram voice mode, 14 behaviour tests, hand-over. |
| `prebasictext.txt` | Pre-read summary of the build prompt: how it maps onto Hermes features, prerequisites, and the three known risks. |
| `BUILD_LOG.md` | Full build record for cross-verification: every phase, test, deviation, remediation and later change, with verification commands. |
| `shadow_zai_handover_status.md` | **Start here when resuming the work.** Current state, what is built, what is blocked and why, and the exact next steps for the builder. |
| `shadow_parallel_tasks.md` | The granular parallel task board (waves, worker contract, hard gates) for the deep-review, Obsidian-export and Discord work. |
| `shadow_master_handover.md` | Earlier combined handover (model cost, deep review, Obsidian, Discord). Detail reference; the task board wins where they differ. |
| `shadow_remediation_handover.md`, `shadow_model_cost_handover.md`, `shadow_retrospective_handover.md`, `shadow_obsidian_export_handover.md`, `shadow_discord_voice_handover.md` | The individual handovers that the master handover merged. Superseded; kept for history. |
| `.zcodeignore` | ZCode workspace file-search ignore rules (default boilerplate). |
| `.env` | **Untracked on purpose.** Holds live API keys (OpenRouter, Anthropic, OpenAI, GitHub, job-search services). Excluded via `.gitignore`. |

## Source inputs (not in this repo)

The real project inputs live locally in `Project Files/` (**gitignored on purpose** — personal/coaching material) and are staged into `~/shadow-src/` inside WSL before building:

- `instructions.md` — full project instructions (Part 1 standing instructions + Part 2 original Self-Authoring prompt); local source: `Project Files/project_instructions.txt`
- `project_context.md` — current project state; local source: `Project Files/# Shadow_work — Project Context (Self-Authoring Suite).txt`
- `Mental_Game_of_Poker_2_Runbook.docx`
- `Combined_Chase_Hughes_Materials_3_2MB.pdf` (referred to in Part 1 as `Combined_Hughes_Opthink_FINAL.pdf`)

## Usage

1. Stage the four input files in `~/shadow-src/` in WSL.
2. Run `shadow_work_hermes_build_prompt.md` in a coding agent inside WSL.
3. The build is gated: it stops for approval after each of the 9 phases.

## Notes

- The remote is the **private** repo `Rizkin/Hermes`. Keep it private: the docs describe a personal coaching project. Personal inputs (`Project Files/`, `voice_samples/`, `.env`) are gitignored and never pushed.
- The OpenRouter key used by the `shadow` profile should have a monthly spend cap set in the OpenRouter dashboard (see Phase 2 of the build prompt).
