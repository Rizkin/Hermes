#!/bin/bash
# Deep-review gate: no LLM. Triggers the paused Opus job only when a threshold or a flag says so.
P=/home/rizwa/.hermes/profiles/shadow
exec /home/rizwa/.local/bin/shadow-retro-gate --db "$P/state.db" --state "$P/state/retro_state.json" \
  --flag "$P/knowledge/.deep_review_requested" --quiet-skip \
  --trigger-cmd "/home/rizwa/.local/bin/shadow-cron-trigger <RETRO_JOB_ID>"
