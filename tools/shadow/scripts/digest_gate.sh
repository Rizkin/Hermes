#!/bin/bash
# Session-digest gate: no LLM. Starts the cheap-model digest job for the oldest finished, undigested session.
P=/home/rizwa/.hermes/profiles/shadow
exec /home/rizwa/.local/bin/shadow-digest-gate --db "$P/state.db" --state "$P/state/digest_state.json" \
  --knowledge "$P/knowledge" --quiet-skip --trigger-cmd "/home/rizwa/.local/bin/shadow-cron-trigger <DIGEST_JOB_ID>"
