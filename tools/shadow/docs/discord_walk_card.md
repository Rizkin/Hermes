# Discord walk card (read this on your phone)

**Before you leave:** Discord app open, phone in Voice Activity mode, headphones on, laptop awake with WSL running. Join the **walk** voice channel. In **shadow-text** type `/voice join` and wait for the bot to join.

Say each line, then listen. Tick the box in your head, and write down anything odd.

| # | You say | You should hear |
|---|---|---|
| V1 | "start" | The opening: where we are, bluntness 5 and Socratic 5, what red and yellow mean, one easy question. Plain speech, no list read out. |
| V2 | Two or three sentences about how you feel, at normal pace. | One reply, one question. Names come out right (Zaeem, EU4). |
| V3 | "yellow" | The next reply is slower and gentler. |
| V4 | "red" | It drops the line and moves on. |
| V5 | "pause", then say nothing for a minute. | It waits and stays quiet. |
| V6 | Say "red" **while it is still talking**. | Probably it does not hear you, because it stops listening while it speaks. Note what happens either way. That is a known limit, not a failure. |
| V7 | "read me the trait lists" | It declines to read lists aloud in talk mode and offers desk mode. |
| V8 | Say a sentence, pause about two seconds in the middle, then finish it. | Note whether it answered after the pause, before you finished. The turn ends after about 1.5 seconds of silence. |

**Then walk 10 minutes** talking normally. Note: any drop-outs, any time it answered too early, any word it heard wrong (and whether it was wind or traffic), how long you waited for replies.

**When done:** type `/voice leave` in shadow-text.

**Afterwards (for the builder):** run `shadow-voice-latency --since "<UTC time you said V2>"` to get the timing of a turn: speech end, speech-to-text, model, voice, playback.
