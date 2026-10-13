#!/usr/bin/env python3
"""Build the talk-core SOUL.md in staging. Removes ONLY desk-only blocks that exist verbatim in knowledge/instructions.md,
changes one header sentence, adds one pointer line and one baseline rule. Verifies every removed line is in instructions.md."""
import difflib, hashlib, os, re
P = "/home/rizwa/.hermes/profiles/shadow/"
W = "/home/rizwa/shadow-work/tier/"
soul = open(P + "SOUL.md", encoding="utf-8").read()
inst = open(P + "knowledge/instructions.md", encoding="utf-8").read()
L = soul.split("\n")
tok = lambda s: round(len(s) / 3.8)

def idx(prefix, start=0):
    for n in range(start, len(L)):
        if L[n].startswith(prefix):
            return n
    raise SystemExit("missing marker: " + prefix)

w0 = idx("WRITING RULES")
w1 = idx("HOW TO WORK WITH ME")           # removed: [w0, w1)
l0 = idx("==================== FAULTS LISTS")
tail = idx("Don't begin until I say")      # last Part 2 line, kept; removed: [l0, tail)
removed = L[w0:w1] + L[l0:tail]
missing = [r for r in removed if r.strip() and r not in inst]
assert not missing, f"{len(missing)} removed lines NOT found in instructions.md: {missing[:3]}"

pointer = ("Desk-only material is not loaded in talk mode: the WRITING RULES and the exact Present Authoring lists. "
           "They are verbatim in knowledge/instructions.md; in desk mode the desk-draft and lists skills read them there. "
           "Never recite a list or trait item from memory.")
new = L[:w0] + [pointer] + L[w1:l0] + L[tail:]
out = "\n".join(new)

old_hdr = "Resume from the current position in `knowledge/project_context.md`. Phase 0 is done."
assert old_hdr in out
out = out.replace(old_hdr, "Resume from the current position in `knowledge/state_card.md`, an unedited copy of the key sections of `project_context.md` "
                  "(settings, where we are, epoch map, how to resume). Read the full `knowledge/project_context.md` only when you need detail the card lacks, and for recaps. Phase 0 is done.")
old_start = 'Never begin until Rizwan says "start". Assume talk mode unless he says "desk mode".'
assert old_start in out
out = out.replace(old_start, old_start + "\n\nAt \"start\", do not state or guess how he is: ask for the baseline (mood, energy, sleep, surroundings) and wait for his answer. Never describe a baseline he has not given you.")
open(W + "SOUL.talkcore.md", "w", encoding="utf-8", newline="\n").write(out)

d = "".join(difflib.unified_diff(soul.splitlines(1), out.splitlines(1), "SOUL.md (full)", "SOUL.md (talk core)", n=0))
open(W + "SOUL.talkcore.diff", "w").write(d)
print(f"full SOUL: {len(soul):,} chars ~{tok(soul):,} tok | talk core: {len(out):,} chars ~{tok(out):,} tok | saved ~{tok(soul)-tok(out):,} tok")
print(f"removed {len(removed)} lines: WRITING RULES ({w1-w0} lines) + lists block ({tail-l0} lines); all verified present in instructions.md")
print("md5 full:", hashlib.md5(soul.encode()).hexdigest(), "| md5 talk core:", hashlib.md5(out.encode()).hexdigest())
print("instructions.md untouched:", hashlib.md5(inst.encode()).hexdigest())
print("--- diff stat:", sum(1 for l in d.splitlines() if l.startswith("-") and not l.startswith("---")), "lines removed,", sum(1 for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")), "added")
