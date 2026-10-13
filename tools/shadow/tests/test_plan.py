#!/usr/bin/env python3
import json, os, subprocess, sys, tempfile, time
W = os.path.expanduser("~/shadow-work")
GATE = f"{W}/tier/bin/shadow-plan-gate"; INP = f"{W}/tier/bin/shadow-plan-input"
DB = f"{W}/fixtures/synthetic.db"; NOW = "2026-10-22T12:00:00+00:00"
res = []
def check(n, ok, d=""): res.append(ok); print(("PASS  " if ok else "FAIL  ") + n, d)
def gate(kn, st, *x):
    p = subprocess.run([sys.executable, GATE, "--db", DB, "--knowledge", kn, "--state", st, "--now", NOW, *x], capture_output=True, text=True)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip() else None)
t = tempfile.mkdtemp(); kn = f"{t}/kn"; os.makedirs(f"{kn}/digests"); st = f"{t}/s.json"
rc, o = gate(kn, st, "--dry-run"); check("nothing to plan from -> skip", o["decision"] == "skip", str(o))
open(f"{kn}/digests/a.md", "w").write("d")
rc, o = gate(kn, st, "--dry-run"); check("new digest, no plan -> trigger", o["decision"] == "trigger", str(o))
rc, o = gate(kn, st, "--trigger-cmd", "false"); check("failing trigger -> exit 2, nothing queued", rc == 2 and not os.path.exists(st))
rc, o = gate(kn, st, "--trigger-cmd", "true"); check("trigger ok records queued_at", o.get("triggered") and "queued_at" in json.load(open(st)))
rc, o = gate(kn, st, "--dry-run"); check("not re-queued within 2 h", o["decision"] == "skip", str(o))
os.remove(st); time.sleep(1.1); open(f"{kn}/next_session_plan.md", "w").write("plan")
rc, o = gate(kn, st, "--dry-run"); check("plan newer than sources -> skip", o["decision"] == "skip" and "up to date" in o["reason"], str(o))
time.sleep(1.1); open(f"{kn}/plan_requests.md", "w").write("- 2026-10-22 [his] more Zaeem\n")
rc, o = gate(kn, st, "--dry-run"); check("his new request makes the plan stale -> trigger", o["decision"] == "trigger", str(o))
p = subprocess.run([sys.executable, INP, "--knowledge", kn], capture_output=True, text=True)
check("manifest lists digest, requests, previous plan, output path", all(x in p.stdout for x in ("a.md", "plan_requests.md", "previous plan:", "plan_output_path:")))
p = subprocess.run([sys.executable, INP, "--knowledge", tempfile.mkdtemp()], capture_output=True, text=True)
check("empty knowledge -> [SILENT]", "[SILENT]" in p.stdout)
print("ALL PASS" if all(res) else f"{res.count(False)} FAILED"); sys.exit(0 if all(res) else 1)
