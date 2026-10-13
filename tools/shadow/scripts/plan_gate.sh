#!/bin/bash
# Session-planner gate: no LLM. Refreshes the state card (so a new plan is visible), then starts the A3 planner when there is new material.
P=/home/rizwa/.hermes/profiles/shadow
/home/rizwa/.local/bin/shadow-state-card --knowledge "$P/knowledge" > /dev/null 2>&1
exec /home/rizwa/.local/bin/shadow-plan-gate --db "$P/state.db" --knowledge "$P/knowledge" --state "$P/state/plan_state.json" \
  --quiet-skip --trigger-cmd "/home/rizwa/.local/bin/shadow-cron-trigger <PLANNER_JOB_ID>"
