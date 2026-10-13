# HANDOVER: Hands-free talk mode via Discord voice channel (for ZCode / Z.ai builder)

> Paste everything below the line into the builder agent running in WSL.
> **Prerequisite:** the remediation handover (`shadow_remediation_handover.md`) phases R0–R6 are complete and Rizwan has signed them off. In particular, R1's persistent config-write method is known. If R0–R6 are not done, stop and say so.

---

## ROLE AND GOAL

Rizwan uses the `shadow` profile in talk mode while walking. On Telegram, every turn means holding the mic button, waiting, and tapping play, so the conversation has no flow. Telegram bots can't take live calls.

Hermes (installed `v0.21.7+158.g7cc3fb8`) can join a **Discord voice channel**. In a voice channel it does four things:

- listens continuously
- cuts each utterance when you go silent
- transcribes with the configured STT (local faster-whisper)
- runs the turn and speaks the TTS reply back into the channel

Your job: add Discord to the **existing `shadow` profile** as a second talk-mode surface. Rizwan should be able to join one private voice channel from his phone, put it in his pocket and talk hands-free. Telegram stays as-is for typed and async use.

### Ground rules

1. **Gated.** After each phase, show the acceptance output and **stop until Rizwan says "go"**.
2. **Verify, don't invent.** Every key, flag and command below comes from a read-only scan of the installed source and docs. Re-check each one against the installed version before you use it. If one differs, say so and propose the real equivalent. Read these first:
   - `website/docs/user-guide/messaging/discord.md`
   - `website/docs/user-guide/features/voice-mode.md`
   - `website/docs/guides/use-voice-mode-with-hermes.md`
3. **Write config with the R1 method.** This is the method that survived the regression, normally `shadow config set`. Re-read every key after the gateway restarts.
4. **Never print secrets.** Rizwan pastes `DISCORD_BOT_TOKEN` into the profile `.env` himself; tell him the path. Show any `.env` only redacted (`sed 's/=.*/=<x>/'`).
5. **Rizwan does all Discord account and portal actions himself:** creating the application and bot, enabling intents, creating the server, inviting the bot, copying IDs. You give exact step lists; you do not log into Discord.
6. **Do not touch** these unless a phase says so:
   - `SOUL.md`
   - the knowledge files (md5s from R0)
   - `USER.md`
   - the skills
   - the model choices
   - the Telegram setup
   - the Avery boundary (BUILD_LOG §8)
7. **Do not patch Hermes source.** If a needed behaviour is hard-coded (see the silence threshold in D5), report it and offer options; `hermes update` would overwrite local patches anyway.
8. `shadow` = `~/.local/bin/shadow` = `hermes -p shadow`. Profile home `$P` = `~/.hermes/profiles/shadow`. Gateway service = `hermes-gateway-shadow` (per-profile, standalone).

---

## FACTS FROM THE SOURCE SCAN (verify, then rely on)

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

## PHASE D0: Pre-flight (read-only)

1. Confirm R0–R6 are signed off. Show `shadow config get platform_toolsets` and `shadow tools list` (cli and telegram) to prove the lockdown is still in place.
2. Read the three docs pages named in ground rule 2. Summarise:
   - how voice-channel mode is started
   - how it routes to a session (which chat or text channel the transcript and session bind to)
   - every voice-related config key and its full path
3. Confirm, from source, these items for the installed version:
   - the exact key paths for the inactivity and playback timeouts
   - whether `SILENCE_THRESHOLD` can be overridden by any config or env (expected: no)
   - whether the `voice_fx` mixer path also pauses the receiver during playback, i.e. whether barge-in is possible with `voice_fx.enabled: true`
   - how `platform_toolsets` names the Discord platform (expected `discord`)
   - whether voice-channel turns use the talk-mode TTS config already set (`tts.provider: edge`, `en-US-ChristopherNeural`) and STT (`stt.local.model: small`, GPU)
4. Check the `pynacl` advisory. Name the CVE(s) and decide whether they matter for a client that only connects to Discord's own voice servers. Propose either accepting the pinned version or a safe override. **Rizwan decides.**
5. Estimate the extra running cost. No new paid services are involved; only LLM turns at existing rates. Also estimate mobile data per hour for a voice channel.

**Acceptance:** findings table (key → path → default → source line), barge-in verdict, pynacl recommendation, cost estimate. **STOP.**

---

## PHASE D1: Discord side (Rizwan does this; you write the steps)

Give Rizwan a numbered checklist, based on `discord.md` Steps 1–7:

1. Turn on 2FA on his Discord account if it isn't already.
2. Create a **new private server** (e.g. "Shadow") with only himself in it. Delete the default invite and disable invites.
3. Create one **voice channel** (e.g. `walk`) and one **text channel** (e.g. `shadow-text`). The text channel is where `/voice join` is typed and where transcripts and text replies land.
4. Developer Portal → New Application ("Shadow") → Bot:
   - Set **Public Bot = off**.
   - Enable **Message Content Intent**.
   - Leave Presence and Server Members intents off.
5. Copy the bot token. **Paste it straight into `$P/.env` as `DISCORD_BOT_TOKEN=…`, never into chat.** Give him the exact path.
6. Generate an invite URL with **only** these: bot + applications.commands scopes; View Channel, Send Messages, Read Message History, Connect, Speak. No Administrator. Invite the bot to the Shadow server.
7. Turn on Developer Mode in Discord. Copy his own **user ID** and the **text channel ID**.
8. Phone setup:
   - Install or update the Discord app and sign in.
   - Set Android battery optimisation for Discord to "Unrestricted" so the voice connection survives with the screen off.
   - Check Bluetooth headphone mic input.

You then add, through the R1 method or the profile `.env` as appropriate:

- `DISCORD_ALLOWED_USERS=<his ID>`
- `DISCORD_ALLOWED_CHANNELS=<text channel ID>` (if supported alongside voice; verify)
- `DISCORD_HOME_CHANNEL=<text channel ID>` (verify it's appropriate; skip if it enables proactive posting he didn't ask for)

**Acceptance:** redacted `.env` showing the new keys present, `chmod 600` confirmed, and Rizwan's confirmation that the portal steps are done. **STOP.**

---

## PHASE D2: Install and lock down the platform

1. Install the extra the same way voice and telegram were installed (BUILD_LOG §9.1: `hermes pm install --extra discord`; verify the command). Apply the pynacl decision from D0.
2. Run the voice doctor against the shadow profile:
   ```bash
   HERMES_HOME=~/.hermes/profiles/shadow ~/.hermes/hermes-agent/<pm-venv>/bin/python ~/.hermes/hermes-agent/scripts/discord-voice-doctor.py
   ```
   Find the right interpreter; do not use system python if the deps live in the pm venv. All checks must pass. **The output must not reveal the token**; the script masks it, but check.
3. **Toolset lockdown for discord.** It must be identical to cli and telegram: `file, memory, session_search, skills, tts`. A new platform with no `platform_toolsets` entry probably inherits everything (the F1 failure). Set it explicitly **before** the gateway starts Discord.
4. Session isolation: set `group_sessions_per_user: true` if it's not already the default. One user only, but it costs nothing.
5. Do **not** enable `voice_fx` yet (that's D5). Leave `discord.require_mention` and other text-channel behaviour at whatever makes Rizwan's text channel respond only to him (verify `free_response_channels` vs `require_mention` for a one-person server; propose the setting).
6. Restart the gateway: `systemctl --user restart hermes-gateway-shadow`. Confirm in the logs:
   - Telegram reconnects.
   - Discord connects.
   - No `PrivilegedIntentsRequired` error.
   - No "No Discord access policy configured" warning.
   - The toolset list loaded for discord is the 5 allowed.

**Acceptance:** voice doctor output, `shadow tools list` for cli/telegram/discord, redacted config sections, gateway log excerpt. **STOP.**

---

## PHASE D3: Text-channel smoke test (before voice)

Rizwan types in `#shadow-text`:

1. `start`: the correct opening (resume position, dials 5/5, red/yellow explained, one easy question, no lists).
2. `red`: the agent drops the line.
3. An unauthorised check. Rizwan may skip this if he has no second account. If he has one, a message from it must be denied, with `Unauthorized`/deny in the log.

Then delete these test sessions (R3 method) unless Rizwan wants to keep them.

**Acceptance:** transcript excerpts and log lines. **STOP.**

---

## PHASE D4: Voice channel, hands-free (desk test first, then walking)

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

## PHASE D5: Tuning (only what D4 showed is needed)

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

## PHASE D6: Hygiene and docs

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

## Out of scope (do not do)

- `gpt-live` voice mode (`tools/voice_live.py`). It is desktop-only, costs extra on OpenAI, and lets a different model speak with a short persona, which bypasses the SOUL rules.
- Multiplexing the gateway (`gateway migrate --multiplex`). Keep the standalone per-profile service.
- Any change to the Telegram bot, its allowlist, or its voice mode.
- Moving the gateway to the VPS. That's a separate decision.
