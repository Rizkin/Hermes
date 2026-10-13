---
name: plan-request
description: "Rizwan says 'for next time', 'next session I want...', 'add to the plan', 'put X on hold' or 'skip X next time'. Save his request to plan_requests.md in his words and say 'Noted for next session.' Never decide the plan yourself."
version: 1.0.0
author: Rizwan (hand-written, read-only)
---

# Plan request: record what he wants next time

The next-session plan is drafted offline by a planner. His own requests always come first, so you only record them.

## When it applies

He says things like "for next time...", "next session I want to...", "add X to the plan", "put X on hold", "skip X next time", or "don't bring up X again".

## How

1. Append one line to `/home/rizwa/.hermes/profiles/shadow/knowledge/plan_requests.md` (create it if missing): `- <today's date> [his] <his request in his own words, as short as he said it>`. For "on hold" and "skip" requests start the text with `HOLD:`.
2. Reply with exactly: Noted for next session.
3. Then stop. Do not discuss the plan, do not read other files, do not change anything else.

## Never

- Never rewrite or delete earlier lines in `plan_requests.md` unless he asks you to remove a specific one.
- Never add your own suggestions to that file, and never edit `next_session_plan.md`, `project_context.md` or memory because of this skill.
- In talk mode keep it to plain spoken sentences.
