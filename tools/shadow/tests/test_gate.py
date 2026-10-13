#!/usr/bin/env python3
"""Run shadow-retro-gate against every gate scenario. Prints a PASS/FAIL matrix."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

W = os.path.expanduser("~/shadow-work")
GATE = sys.argv[1] if len(sys.argv) > 1 else f"{W}/build/bin/shadow-retro-gate"
spec = json.load(open(f"{W}/fixtures/scenarios/scenarios.json"))
fails = 0
print(f"{'scenario':14} {'expect':8} {'got':8} {'state':9} {'flag':8} result")
for sc in spec["scenarios"]:
    tmp = tempfile.mkdtemp()
    state, flag = f"{tmp}/state.json", f"{tmp}/flag"
    json.dump(sc["state"], open(state, "w"))
    if sc["flag"]:
        open(flag, "w").write("reason")
    before = open(state).read()
    cmd = [sys.executable, GATE, "--db", sc["db"], "--state", state, "--flag", flag, "--now", spec["now"]]
    if sc["trigger_cmd"]:
        cmd += ["--trigger-cmd", sc["trigger_cmd"]]
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        res = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        res = {"decision": "ERR"}
    after = json.load(open(state))
    changed = open(state).read() != before
    ok = res.get("decision") == sc["expect"]
    if sc["expect_state_changed"] is not None:
        ok &= changed == sc["expect_state_changed"]
        if sc["expect_state_changed"] is False:
            ok &= (not sc["flag"]) or os.path.exists(flag)
        elif sc["flag"]:
            ok &= not os.path.exists(flag)
    if sc["name"] == "rollover":
        ok &= after["runs_this_month"] == 1 and after["month"] == "2026-10"
    if sc["name"] == "t150_cmdfail":
        ok &= p.returncode == 2
    fails += not ok
    print(f"{sc['name']:14} {sc['expect']:8} {res.get('decision'):8} {('changed' if changed else 'same'):9} "
          f"{('kept' if os.path.exists(flag) else ('none' if not sc['flag'] else 'removed')):8} {'PASS' if ok else 'FAIL'}  [{res.get('reason','')}]")
    shutil.rmtree(tmp)
# dry-run must never touch state even when it would trigger
tmp = tempfile.mkdtemp()
sc = [s for s in spec["scenarios"] if s["name"] == "t150"][0]
json.dump(sc["state"], open(f"{tmp}/s.json", "w"))
b = open(f"{tmp}/s.json").read()
p = subprocess.run([sys.executable, GATE, "--db", sc["db"], "--state", f"{tmp}/s.json", "--flag", f"{tmp}/f", "--now", spec["now"],
                    "--trigger-cmd", "true", "--dry-run"], capture_output=True, text=True)
ok = open(f"{tmp}/s.json").read() == b and json.loads(p.stdout)["decision"] == "trigger"
fails += not ok
print(f"{'dry-run':14} {'trigger':8} {'trigger':8} {'same':9} {'-':8} {'PASS' if ok else 'FAIL'}")
print("ALL PASS" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
