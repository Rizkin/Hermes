#!/usr/bin/env python3
import json, os, shutil, subprocess, sys, tempfile
W = os.path.expanduser("~/shadow-work")
GATE = f"{W}/tier/bin/shadow-digest-gate"; INP = f"{W}/tier/bin/shadow-digest-input"
DB = f"{W}/fixtures/synthetic.db"; NOW = "2026-10-20T12:00:00+00:00"
res = []
def check(n, ok, d=""): res.append(ok); print(("PASS  " if ok else "FAIL  ") + n, d)
def gate(st, kn, *x):
    p = subprocess.run([sys.executable, GATE, "--db", DB, "--state", st, "--knowledge", kn, "--now", NOW, *x], capture_output=True, text=True)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip() else None)
t = tempfile.mkdtemp(); st = f"{t}/s.json"; kn = f"{t}/kn"; os.makedirs(kn)
rc, o = gate(st, kn, "--dry-run")
# synthetic.db: telegram voice (3 turns), discord (4), cli (3), delete-target (2 turns), short (1), active (3 but <30min), cron
check("oldest qualifying session is picked, active/short/cron excluded", o["decision"] == "trigger" and o["session"] == "20261018_043000_a1b2c3" and o["pending"] == 3, str(o))
rc, o = gate(st, kn, "--trigger-cmd", "false")
check("failing trigger leaves no queued entry and no current", rc == 2 and not json.load(open(st)).get("queued") and "current" not in json.load(open(st)), str(o))
rc, o = gate(st, kn, "--trigger-cmd", "true")
s = json.load(open(st))
check("successful trigger records current + queued", o.get("triggered") is True and s["current"] == "20261018_043000_a1b2c3" and "20261018_043000_a1b2c3" in s["queued"])
rc, o = gate(st, kn, "--dry-run")
check("queued session is not picked again within 3 h", o["session"] != "20261018_043000_a1b2c3", str(o))
os.makedirs(f"{kn}/digests"); open(f"{kn}/digests/20261019_093000_d4e5f6.md", "w").write("d")
rc, o = gate(st, kn, "--dry-run")
check("session with an existing digest is skipped", o["session"] not in ("20261019_093000_d4e5f6",), str(o))
# input script
p = subprocess.run([sys.executable, INP, "--db", DB, "--state", st, "--knowledge", kn], capture_output=True, text=True)
check("input script writes transcript + manifest", "SESSION DIGEST INPUT READY" in p.stdout and os.path.exists(f"{kn}/digest_input.md") and f"digests/20261018_043000_a1b2c3.md" in p.stdout)
txt = open(f"{kn}/digest_input.md").read()
check("transcript has voice mark and no tool rows/summary", "(voice)" in txt and "MUST NOT APPEAR" not in txt and '{"x": 1}' not in txt)
os.remove(st)
p = subprocess.run([sys.executable, INP, "--db", DB, "--state", st, "--knowledge", kn], capture_output=True, text=True)
check("no current session -> [SILENT] instruction", "[SILENT]" in p.stdout)
rc, o = gate(st, kn, "--quiet-skip", "--dry-run")
shutil.rmtree(t)
print("ALL PASS" if all(res) else f"{res.count(False)} FAILED"); sys.exit(0 if all(res) else 1)
