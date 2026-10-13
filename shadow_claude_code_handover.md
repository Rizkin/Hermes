# HANDOVER TO CLAUDE CODE: Shadow_work on Hermes — done vs pending (14 Oct 2026)

> **Start here.** This supersedes `shadow_zai_handover_status.md` and every `shadow_*` file before it; `BUILD_LOG.md` is the full evidence history (newest sections at the bottom). Rules that bind you are in §5; the live inventory in §3 was re-verified against the running system today.
>
> **What happened recently (context):** the Discord voice pipeline was completed and closed (D3–D6): stop-word misrecognition ("red"→"bread", "pause"→"Posh") was fixed by upgrading STT to `large-v3-turbo` + an `initial_prompt` vocabulary bias; TTS voice was switched to **Sonia UK** (Rizwan disliked Christopher; a NeuTTS clone of his own voice was built and parked — works, but 72–84 s synthesis per reply on CPU makes it unusable live); Discord test sessions were deleted, jobs resumed, docs pushed (commit `cf739ff`).

## 1. Done and verified (do not redo)

| Area | State |
|---|---|
| Original build, remediation R0–R6, isolation, lockdown | Done. Toolsets for cli/telegram/discord are exactly `file, memory, session_search, skills, tts`; memory writes approval-gated; `grep -cE "anthropic/\|x-ai/" $P/config.yaml` = 0. |
| Telegram | Text chat with the same agent (A5, same SOUL/state card/skills). **Text-only since 14 Oct** (`/voice off`; voice notes in are still transcribed). Allowlist = Rizwan only (2046451722). |
| Discord voice | D0–D6 **complete**: bot "Shadow#1690" on "Herme's playground" (text `general` 1559408732411269192, voice `General` 1559408732411269194), Rizwan allowlisted (909495794481119303), V1–V8 executed on Sonia UK, STT turbo + vocabulary bias verified clean, 10-min walk still open (Rizwan's time). |
| Model tiers | A5 `qwen/qwen3.7-flash` main/talk/titles/compression (reasoning none, Alibaba host); A4 `deepseek/deepseek-v4.1-flash` digests; A3 `moonshotai/kimi-k2.6` planner + `/model draft` + fallback; A2 `deepseek/deepseek-v4-pro` `/model desk`; A1 `anthropic/claude-opus-5.5` deep-review job only. |
| Deep review | Gate (3 h, no LLM) + Opus job tested twice live; "deep review" phrase works on the current SOUL. |
| Save recap | `.save_recap_requested` → `shadow-recap-promote` (byte-exact backup + promote + state-card refresh). Do not revert to model-driven saves. |
| Session digest + next-session planner | Gates (30 min) + jobs built and smoke-tested; not yet proven on a real unscripted conversation (see Pending B4). |
| Obsidian export | Live, one-way, tokenless remote; `Shadow_work/` with Sessions/Days/Status/Reviews/Plan/Digests; Windows task "Shadow vault sync" pushes. |
| STT accuracy | `stt.local.model: large-v3-turbo` + `stt.local.initial_prompt` (stop-word vocabulary bias: red, yellow, pause, hold on, Zaeem, EU4, bluntness, Socratic, recap). Retest clean. |
| TTS voice | FINAL per Rizwan: `en-GB-SoniaNeural` (Sonia UK). He rejected Christopher; **do not change without his request.** |
| Backup | `shadow-backup` covers knowledge (incl. digests/, plan_requests.md), skills, memories, sessions, plans, `scripts/`, `state/` (retro_state), `cron/jobs.json`, state.db, SOUL.md, configs, and the SOUL backups in `~/shadow-work/tier/backup/` (stored under `backup/` in the zip). Excludes `.env`; skips live sockets in `state/`. |
| Session store | Optimized 13 Oct (3.2 → 1.1 MB); all builder test sessions deleted; FTS zero-hits verified (canary `ZQXCANARY`, Kochi, Deva, Astra, bread, Posh). Do **not** run `sessions optimize` again soon. |

## 2. Live inventory (verified 14 Oct)

- **Cron jobs (8, all active):** `f1ca67c8305c` shadow-deep-review (Opus, telegram:2046451722, year-out schedule — trigger-only) · `20cd2346dcf4` shadow-retro-gate (3 h) · `760b32ec2655` shadow-vault-export (30 min) · `a9d76307a7bc` shadow-recap-promote (5 min) · `cd709b020816` shadow-session-digest (A4, triggered) · `2bfebd114145` shadow-digest-gate (30 min) · `05bc9ffb1796` shadow-session-planner (A3, triggered; **prompt updated to treat `[his]` and `[stated]` tags alike**) · `e8c4aaab826a` shadow-plan-gate (30 min). Gates start triggered jobs via `~/.local/bin/shadow-cron-trigger` (cron `run` on a paused/enabled job exits 0 without running — see traps).
- **Binaries:** `shadow-backup, -cost, -cron-trigger, -digest-gate, -digest-input, -leak-scan, -plan-gate, -plan-input, -recap-promote, -retro-gate, -retro-input, -state-card, -vault-export, -voice-latency` + library `~/.local/lib/shadow_export/`. Cron wrappers live in `$P/scripts/`.
- **Skills (dir 0700, contents read-only):** `deep-review`, `plan-request`, `recap` v1.1.0 + originals `desk-draft, dials, install, lists, rehearse, runbook, shelf`. The husk `skills/autonomous-ai-agents/` has reappeared (empty of SKILL.md; deletion is Rizwan's call).
- **Knowledge folder:** `instructions.md`, `project_context.md`, `state_card.md`, `AGENTS.md` (→ state_card.md), `next_session_plan.md`, `digests/`, `plan_requests.md` (not yet created — no real request made), `runbook_selected.md`, `runbook_full.md` (out of scope), `tool_shelf_sources.md`, leftover `digest_input.md` (raw transcript; deletion is Rizwan's call).
- **NeuTTS clone (parked):** refs at `~/.local/share/shadow-neutts/` (ref_audio.wav 5.9 s + ref_text.txt), side venv `~/.neutts-venv` (Python 3.13.15, CPU torch, torchao 0.17.0, tokenizers 0.22.0, huggingface_hub<1.0, transformers<5 — all pins matter), HF token at `~/.cache/huggingface/token` (600). All needed HF gates are already accepted by Rizwan. ~72–84 s/reply on CPU — async-only use.
- **Spend:** $7.71 of the $12 OpenRouter cap.
- **STT infra:** systemd drop-in `hermes-gateway-shadow.service.d/cuda.conf` injects `LD_LIBRARY_PATH` from `~/.cuda-libs`; without it faster-whisper falls back to CPU (works, slower). Whisper vocabulary bias lives in `stt.local.initial_prompt`.

- **`cron doctor` warnings are expected:** after the laptop/WSL sleeps, the 30-min and 3-h gates log "last fire was catch-up after missed fire" (seen 14 Oct, 3.8-4.7 h late). They clear at the next on-time fire; the gates simply skip runs while asleep. Not a fault.

## 3. Protected files (md5s — check before and after any change)

| File | md5 | Rule |
|---|---|---|
| `SOUL.md` | `2a1839ce7f3b9f5d489568e236fc2771` | Rizwan's own rewrite. Never edit or "restore" without his request. |
| `knowledge/instructions.md` | `f893757e84cc36d8acc2d6386e380ad8` | His hand edit. Never edit. |
| `knowledge/project_context.md` | `03606dcaebd49f5a3d34f569978de21d` | Changes only via a saved recap. |
| `memories/USER.md` | `28a37627d43ac236c5e70aad33cb8474` | Two `[stated]` entries only. |
| `knowledge/state_card.md` | varies | Gate-rebuilt; expected to change. |

## 4. Pending

### A. Rizwan (decisions or his time — do not do these for him)
1. `/new` in Telegram, then **one real session** ("start", a story, a "red", a "for next time, …"). This unlocks builder item B4.
2. **Discord D4 leftovers whenever he fancies:** the 10-minute outdoor walk on mobile data, and (if he wants the numbers) V-test latency via `shadow-voice-latency --since "<UTC>"`. V1–V8 themselves are done.
3. **Decisions:** R4 exposure (unrelated keys in `D:\Hermes\.env`, full PDFs in `Project Files\`, `~/shadow-src/extract/`); delete the reappeared `skills/autonomous-ai-agents/` husk; delete `knowledge/digest_input.md`; vision toolset for scoreboard photos; lower the OpenRouter cap (steady-state projection ≈ $2–8/month).

### B. Builder (you), in priority order
1. **B4 — first real-use verification (after A1):** confirm a digest + the next-session plan appear for his real session (`knowledge/digests/`, `next_session_plan.md`, `shadow cron runs`), read them for invented detail, confirm `Plan/` and `Digests/` notes reached the vault, and watch the `deep-review` / `plan-request` skill triggers on the current SOUL (one trigger miss was seen with an odd suffix — if a skill misses, propose a one-line SOUL pointer to Rizwan; his file).
2. **Watch items, no action unless seen:** "red" acknowledged but the same story continued (one occurrence; fix would be a SOUL.md change = his); option formatting in voice; Telegram polling blips; Qwen host speed variance.
3. **Housekeeping when convenient:** `~/shadow-work/` pruning (keep `tier/backup/` — it is the SOUL rollback path); the NeuTTS parked stack (`~/.neutts-venv`, `~/.local/share/shadow-neutts/`, HF token) — keep unless Rizwan says otherwise.
4. **Docs:** keep `shadow_zai_handover_status.md` superseded-pointer convention if you write a new status file; BUILD_LOG sections 1, 4, 5 already carry in-place pointers — add more only where a new change supersedes them.

### C. Traps (verified; do not rediscover)
1. `wsl.exe bash -lc '…'` eats `$variables` and breaks nested heredocs — write script files under `/mnt/d/Hermes/` and run them.
2. Config only via `shadow config set` / `shadow tools` / `shadow cron edit` — a hand-edit torn write once restored a pre-lockdown "last known good" and dropped the entire Phase 5 config. Re-read every key after gateway restarts; check `backups/config/*.good`.
3. Reasoning keys live under `agent:` (`agent.reasoning_effort`, `agent.reasoning_overrides`); `hermes_constants.resolve_reasoning_config` reads only those (line ~1125-1131), so a top-level `reasoning_effort` is silently ignored (live config: `agent.reasoning_effort: low`, top-level unset, Qwen override `none`). Qwen needs `none` (`low`/`minimal` are ignored by it). *(Corrected 14 Oct: an earlier version of this line said the opposite.)*
4. `hermes cron run` on a paused job exits 0 without running — use `shadow-cron-trigger`. Per-job toolsets only via `cron/jobs.json` edit under its lock (`.jobs.lock`) with a backup.
5. Skills top dir gets re-widened to 0700 by Hermes sync on use — protection = read-only contents + md5s + `background_review: false` + curator paused.
6. The file tool blocks `.env` reads (by design), but there is no general path jail — the lockdown is toolset + SOUL rules.
7. Platform INFO logs go to `$P/logs/agent.log`, not the journal; journal only carries WARNING+.
8. Bare-shell faster-whisper tests need `LD_LIBRARY_PATH=$HOME/.cuda-libs/nvidia/{cublas,cudnn,cuda_nvrtc}/lib:/usr/lib/wsl/lib`; the gateway's systemd drop-in already has it.
9. Regex graders misfire — read model replies when judging behaviour. Always `shadow chat -Q --oneshot -q "…"`; bare `shadow` opens interactive.
10. Rizwan hand-edits SOUL.md/instructions.md — md5-check against §3 before changing anything nearby.
11. NeuTTS side venv: pins are load-bearing (torch/torchaudio CPU index wheels; torchao 0.17.0 — 0.18 removed `torchao.dtypes.nf4tensor` which torchtune imports; tokenizers 0.22.0; huggingface_hub<1.0; transformers<5). Rebuild with ONE resolver pass, never piecemeal.
12. `.env` CRLF corrupts tokens — `sed -i "s/\r$//"` if seen. Model repos `neuphonic/*` are HF-gated (auto-approve); token at `~/.cache/huggingface/token`.

## 5. Hard gates
Stop and report if: any protected md5 differs from §3 without Rizwan saying so; `config.yaml` gains `anthropic/` or `x-ai/`; toolsets differ from the 5; `shadow-leak-scan` hits anything in an output, the vault or a git diff; `ZQXCANARY` appears in live data, the vault or GitHub; a test would push the month over $12; a task fails twice; conflict markers appear in the vault.

## 6. Verify current state (WSL)
```bash
P=~/.hermes/profiles/shadow
shadow cron list ; shadow cron doctor
shadow config get model.default ; shadow config get stt.local.model ; shadow config get tts.edge.voice
shadow tools list | grep -c enabled        # 5 per platform
grep -cE "anthropic/|x-ai/" $P/config.yaml # 0
( cd $P && md5sum SOUL.md knowledge/instructions.md knowledge/project_context.md memories/USER.md )
python3 ~/.local/bin/shadow-retro-gate --db $P/state.db --state $P/state/retro_state.json --flag $P/knowledge/.deep_review_requested --dry-run
shadow-cost
```

## 7. Rollback anchors
- SOUL.md: `~/shadow-work/tier/backup/` (his user-rewrite `f27b05e4…`, full original `81c67e40…`) — only with Rizwan's agreement, then quiet-window gateway restart.
- Tier/models: `~/shadow-work/tier/backup/config.yaml.pre-tier` + re-set `agent.reasoning_overrides`.
- Full profile: latest `~/backups/shadow-YYYYMMDD.zip` (excludes `.env`; includes everything else incl. cron wiring since 14 Oct).

## 8. Update (14 Oct, late)
- **Telegram is text-only.** Rizwan sent `/voice off` in the chat; `gateway_voice_mode.json` now shows `telegram:2046451722: off` (replies are text, no TTS). Incoming voice notes are still transcribed locally. Discord voice is unchanged (it is the voice surface). Undo: `/voice tts` in the chat.
- **Whisper unloads after 5 idle minutes:** `stt.local.unload_after_idle_seconds: 300` (was 0), applied with `shadow config set`, config backup `config.yaml.pre-unload-20261013-201831`, gateway restarted in an idle window; other keys re-verified unchanged. Frees about 2.3 GB of GPU memory when idle; the first voice message after a pause reloads the model (a few seconds). Unload itself not yet observed (needs a voice message plus 6 min silence, then `nvidia-smi`). Undo: set it back to 0 and restart the gateway.
- **Ollama checked (14 Oct), not adopted:** qwen3.5:0.8b / Ling-3.0-tiny reply in 0.7-0.9 s warm but ignore "red", invent settings and give canned replies; qwen3.5:2b needs 3-4.6 s (part on CPU) and invents; 9B takes 8-32 s. None replaces A5 (Qwen3.7 Flash via OpenRouter, 1.7-3.5 s through Hermes). Whisper cannot be replaced by Windows speech-to-text: the bot, not the PC, receives Discord audio.
