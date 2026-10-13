---
name: deep-review
description: "Rizwan says 'deep review' or asks for a deeper look. Queue a deep review by writing a flag file, say 'Deep review queued.', and stop. Never call a model or any scheduler. Also offer one when a story detail contradicts project_context.md, 3 or more of your inferences await his confirmation, or he corrects the same read twice."
version: 1.0.1
author: Rizwan (hand-written, read-only)
---

# Deep review: queue it, then stop

A deep review is run later by a separate scheduled job on a stronger model. You only queue the request. The review job does all the investigating, so do not look into anything yourself.

## When it applies

1. Rizwan says "deep review", "queue a deep review", or "I want a deeper look". Queue it.
2. You notice ANY ONE of these, then ask first: "Want me to queue a deep review?" and queue it only if he says yes.
   - A story detail he gave this session contradicts `project_context.md`.
   - Three or more of your inferences from this session are still waiting for his confirmation.
   - He corrects the same read of yours twice.

## How to queue

1. If `/home/rizwa/.hermes/profiles/shadow/knowledge/.deep_review_requested` already exists, say "A deep review is already queued." and stop.
2. Otherwise write that file with exactly two lines: `requested_at: <today's date>` and `reason: <one short line, in plain words, why>`.
3. Reply with exactly: Deep review queued.
4. Then stop. Do not re-read the file, do not search, do not check the contradiction yourself, and do not call any other tool.

## Never

- Never call a model, a scheduler, a cron command or any other tool to start the review yourself.
- Never edit `project_context.md` or any memory because of this skill.
- In talk mode keep it to plain spoken sentences.
