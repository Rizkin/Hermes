# HANDOVER TO Z.AI: where the Shadow_work build stands (13 Oct 2026, evening)

> Read this first when you resume. Claude (Sonnet 5.5) executed most of `shadow_parallel_tasks.md` while you were paused. Everything below was verified live; evidence is in `BUILD_LOG.md` (section "Deep retrospective, save flow and Obsidian export") and in `~/shadow-work/` in WSL (`L/` live-test outputs, `baseline/` hashes, test scripts per task id).
> Rules that still bind you: gated work, no secrets in output, no commits without Rizwan's "go" unless he has said otherwise, protected files unchanged (md5 baselines below), no Claude or Grok in any interactive slot.

## 1. Status by workstream

| Workstream | Status |
|---|---|
| Remediation R0-R6, model cost M0-M5 | Done (earlier). M4.3 closed: Rizwan's two Telegram voice notes ("Start." and "Red.") were transcribed by local whisper, a spoken reply was generated, and "Red." was answered "Dropped. No more timeline questions." |
| Deep retrospective (Part B) | **Built, tested, live.** Gate active; Opus job enabled but runs only when triggered. |
| Save-recap flow | **Rebuilt and live** (the model-driven save was lossy, see 3.1). |
| Obsidian export (Part C) | **Built and tested; job still PAUSED.** Blocked by the vault's git remote (see 4.1). A clean staged export exists. |
| Discord D0-D2 | Done by you (bot, allowlist, toolsets). |
| Discord D3-D6 | **Not started; needs Rizwan live.** Helper material now exists (see 5). |

## 2. What is installed (WSL, profile `shadow`, `$P=~/.hermes/profiles/shadow`)

| Item | Detail |
|---|---|
| Cron jobs | `f1ca67c8305c` shadow-deep-review (Opus 5.5, low reasoning, delivery `telegram:2046451722`, toolsets `file,session_search,skills`, schedule "every 8760 h" so it effectively never self-fires; **active**) · `20cd2346dcf4` shadow-retro-gate (no-agent, every 3 h, delivery local; **active**) · `a9d76307a7bc` shadow-recap-promote (no-agent, every 5 min, delivery telegram; **active**) · `760b32ec2655` shadow-vault-export (no-agent, every 30 min, delivery local; **PAUSED**) |
| Binaries | `~/.local/bin/`: `shadow-retro-gate`, `shadow-retro-input`, `shadow-cron-trigger`, `shadow-recap-promote`, `shadow-vault-export`, `shadow-leak-scan`, `shadow-voice-latency`. Library `~/.local/lib/shadow_export/` (`render.py`, `writer.py`, `retro_lib.py`). |
| Cron wrappers | `$P/scripts/`: `retro_gate.sh`, `retro_input.py`, `recap_promote.sh`, `vault_export.sh` (cron only runs scripts from this folder). |
| Skills (read-only) | new `deep-review` v1.0.1; `recap` v1.1.0 (steps 4-5 changed: "save" only queues `.save_recap_requested`). |
| State | `$P/state/retro_state.json` (last review = go-live time, 0 runs this month); `$P/state/vault_export_exclude.txt` (empty). |
| Sources in the repo | `tools/shadow/` (bin, lib, scripts, skills, prompts, tests, docs). The installed copies are the live ones; keep the repo copy in sync if you change them. |

How it fits together: Rizwan says "deep review" -> the agent writes `knowledge/.deep_review_requested` -> every 3 h the gate checks (>=150 turns / >=300K est. tokens since the last review, or the flag with >=10 turns; at most 4 a month, 24 h apart, not within 30 min of his last message) -> it starts the Opus job through `shadow-cron-trigger` -> `shadow-retro-input` writes the transcripts to `knowledge/review_input.md` -> Opus writes `knowledge/project_context.new.md` and `knowledge/reviews/<ts>-review.md` and replies with the Telegram message -> Rizwan says "recap" then "save" -> the agent writes `.save_recap_requested` -> within 5 min `shadow-recap-promote` makes a byte-exact backup and promotes the candidate.

## 3. Things the task board got wrong, found by testing (do not undo these fixes)

1. **Model-driven save was lossy.** No terminal tool, so the agent re-typed files: the "backup" was 33,768 B against the original 34,128 B (md5 differed). Fixed with the flag + script flow (backup md5 equals original; live equals candidate; tested 14 offline checks + one live run).
2. **`shadow cron run <paused job>` exits 0.** It prints "Job is paused/disabled; resume it before running." The gate would have burned a monthly slot. Hence `shadow-cron-trigger` (checks `enabled` in `jobs.json`; launches detached, because `cron run` is synchronous and cron scripts time out in seconds). The Opus job therefore cannot be paused: it is enabled with a far-off schedule.
3. No CLI flag sets per-job toolsets. They were set by editing `cron/jobs.json` under its lock (backup `~/shadow-work/baseline/jobs.json.before-toolsets`). Re-check them after any `cron edit`: `python3 -c "import json;print([(j['name'],j.get('enabled_toolsets')) for j in json.load(open('$HOME/.hermes/profiles/shadow/cron/jobs.json'))['jobs']])"`.
4. A stale `project_context.new.md` from an earlier test existed and Opus built on it (correct behaviour, bad input). It is deleted. Never leave candidate files behind after tests; an empty candidate counts as absent.
5. CLI one-shots have `source = oneshot`; voice notes are stored as quoted text; both handled in the exporter.
6. All test sessions are deleted (12). `state.db` free pages may still hold test-marker bytes: `shadow sessions optimize` refuses while the gateway is a live writer; run it with the gateway stopped when convenient (not urgent; the agent cannot read free pages).

## 4. Open items, in the order to do them

1. **Vault token (Rizwan, then you).** `git -C /mnt/c/Users/rizwa/Documents/ObsidianVault remote -v` shows credentials in the URL (never print them; redact with `sed -E 's#//[^@/]+@#//<CREDS>@#'`). Rizwan must revoke the token on GitHub and reset the remote (`git remote set-url origin https://github.com/Rizkin/obsidian-vault.git`, with a new token held by Git Credential Manager or obsidian-git). When `TOKENLESS: yes`:
   ```bash
   bash ~/shadow-work/V1/vw.sh        # re-check, stage to ~/shadow-work/VW1/out, leak-scan (expect 0 hits)
   shadow-vault-export --db $P/state.db --knowledge $P/knowledge --out /mnt/c/Users/rizwa/Documents/ObsidianVault/Shadow_work --exclude-file $P/state/vault_export_exclude.txt
   # wait for the next obsidian-git cycle (<=15 min), then confirm on GitHub with gh (print no token)
   shadow cron resume 760b32ec2655    # only after the first export is verified
   ```
   Do not run git in the vault. Never write outside `Shadow_work/`.
2. **Discord D3-D6** with Rizwan present (about 40 minutes): follow `shadow_master_handover.md` Part D and the task board Wave 8. **Pause the gate (`20cd2346dcf4`) and the export job (`760b32ec2655`) during the walk** so test sessions are not counted or exported (leave the recap-promote job running: it is silent unless a save is queued). Delete the Discord test sessions afterwards, then resume them. The phone card is `tools/shadow/docs/discord_walk_card.md`; time a turn with `shadow-voice-latency --since "<UTC time>"`.
3. **Cheapest-host latency.** Flash was 2.6 s median in the bake-off hour but 13-32 s afterwards (calls up to 127 s, one silent 15 minutes) with a 78% cache-hit rate (DeepSeek Pro 95%, Claude 96%). Voice use will feel this. Measure again at a quiet hour; if it persists, propose to Rizwan (do not apply): `provider_routing.sort: latency` or pinning a caching host, or using Pro as main. His standing decision is cheapest host, any policy.
4. **Rizwan-only decisions** (do not decide for him): R4 exposure (unrelated keys in `D:\Hermes\.env`, `Project Files\` PDFs, `~/shadow-src/extract/`); vision toolset for scoreboard photos; lowering the OpenRouter cap. Also: `skills/autonomous-ai-agents/` has reappeared (writable, dated 03:17) although R2 removed it; ask before deleting.
5. Telegram showed transient polling errors during the tests ("Telegram polling degraded", reconnects). It recovered by itself; the gateway was restarted at go-live and reconnected.

## 5. Numbers to know

- Spend: **$7.07 of $12** at the end of this session (it was $5.72 at the start; the testing cost about $1.35). The projection ignored that most of the month's budget went to the build. Watch `shadow-cost` before starting any new live test.
- Measured Opus review cost on a tiny input (about 70K tokens in total): about $0.4 per run. A real review of 150 turns will cost more (estimate $1-1.5), so the four-reviews-a-month ceiling is about $4-6.
- Live review run time: 53-61 s. Main-model "deep review" flag turn: 63 s. Desk-model recap diff turn: about 2 minutes; the "save" turn on the old design took 15 minutes (the reason for the redesign); on the new design the model turn takes about 85 s.
- Protected md5 baselines (must never change without Rizwan): `SOUL.md` 81c67e40913077e5ae4c55814eec05ba · `instructions.md` c5f0182d18bc29bb7ed738f04db544d0 · `project_context.md` 03606dcaebd49f5a3d34f569978de21d (until he saves a real recap) · `USER.md` 28a37627d43ac236c5e70aad33cb8474.

## 6. Hard gates (unchanged from the task board)

Stop and report if: a protected md5 drifts; `config.yaml` contains `anthropic/` or `x-ai/`; toolsets differ from `file, memory, session_search, skills, tts`; the leak scan hits anything in an output, the vault or a git diff; the test marker `ZQXCANARY` is found in the vault, on GitHub or in live data; a job is resumed before its step; the vault remote has credentials (stop only vault tasks); test spend would push the month over $12; a task fails twice; conflict markers appear in the vault.

## 7. Verify the current state in one go (WSL)

```bash
shadow cron list ; shadow cron doctor
cat $P/state/retro_state.json
python3 ~/.local/bin/shadow-retro-gate --db $P/state.db --state $P/state/retro_state.json --flag $P/knowledge/.deep_review_requested --dry-run
( cd $P && md5sum SOUL.md knowledge/instructions.md knowledge/project_context.md memories/USER.md )
shadow config get model.default ; shadow config get memory.write_approval ; shadow tools list | grep enabled ; grep -c -E 'anthropic/|x-ai/' $P/config.yaml
shadow-cost
```
