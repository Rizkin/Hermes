#!/usr/bin/env python3
import hashlib, os, shutil, subprocess, sys, tempfile
BIN = os.path.expanduser("~/shadow-work/build/bin/shadow-recap-promote")
ORIG = os.path.expanduser("~/shadow-work/baseline/project_context.md.orig")
NOW = "2026-10-20T12:00:00+05:30"
res = []
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()


def check(name, ok, d=""):
    res.append(ok); print(("PASS  " if ok else "FAIL  ") + name, d)


def mk():
    d = tempfile.mkdtemp()
    shutil.copy2(ORIG, f"{d}/project_context.md"); os.chmod(f"{d}/project_context.md", 0o755)
    pass
    return d


def run(d, *extra):
    p = subprocess.run([sys.executable, BIN, "--knowledge", d, "--now", NOW, *extra], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


good = open(ORIG, encoding="utf-8").read().replace("# PART A", "# PART A", 1) + "\n- ZQXCANARY promoted line\n"
# 1 no flag -> silent no-op
d = mk(); before = md5(f"{d}/project_context.md")
rc, out = run(d); check("no flag: silent no-op", rc == 0 and out == "" and md5(f"{d}/project_context.md") == before)
# 2 valid save
open(f"{d}/project_context.new.md", "w").write(good); open(f"{d}/.save_recap_requested", "w").write("requested_at: x\n")
rc, out = run(d)
bk = [f for f in os.listdir(d) if f.startswith("project_context.backup-")]
check("valid save: reports once", rc == 0 and out.startswith("Saved the new project context"), out)
check("backup is a byte-exact copy of the old file", len(bk) == 1 and md5(f"{d}/{bk[0]}") == before)
check("backup name pattern YYYYMMDD-HHMM", bk and bk[0] == "project_context.backup-20261020-1200.md", str(bk))
check("live equals candidate exactly", open(f"{d}/project_context.md", encoding="utf-8").read() == good)
check("mode preserved", oct(os.stat(f"{d}/project_context.md").st_mode & 0o777) == "0o755")
check("state card refreshed from the promoted file", os.path.exists(f"{d}/state_card.md") and "A1. Settings" in open(f"{d}/state_card.md").read(), "(card script installed at ~/.local/bin)")
check("candidate and flag removed", not os.path.exists(f"{d}/project_context.new.md") and not os.path.exists(f"{d}/.save_recap_requested"))
rc, out = run(d); check("second run is a silent no-op", out == "")
# 3 same-minute second save does not overwrite the first backup
open(f"{d}/project_context.new.md", "w").write(good + "x"); open(f"{d}/.save_recap_requested", "w").write("r\n")
run(d); bk2 = sorted(f for f in os.listdir(d) if f.startswith("project_context.backup-"))
check("same-minute backups never overwrite", len(bk2) == 2, str(bk2))
# 4 refusals leave the live file untouched and clear the flag
for name, content in (("empty candidate", ""), ("truncated candidate", good[: int(len(good) * 0.5)]), ("no Part A/B headings", "x" * len(good))):
    d = mk(); b = md5(f"{d}/project_context.md")
    open(f"{d}/project_context.new.md", "w").write(content); open(f"{d}/.save_recap_requested", "w").write("r\n")
    rc, out = run(d)
    check(f"refuses: {name}", out.startswith("Save refused") and md5(f"{d}/project_context.md") == b and not os.path.exists(f"{d}/.save_recap_requested") and not [f for f in os.listdir(d) if f.startswith("project_context.backup")], out[:70])
d = mk(); open(f"{d}/.save_recap_requested", "w").write("r\n"); rc, out = run(d)
check("refuses: candidate missing", out.startswith("Save refused"), out[:60])
# 5 dry run
d = mk(); open(f"{d}/project_context.new.md", "w").write(good); open(f"{d}/.save_recap_requested", "w").write("r\n"); b = md5(f"{d}/project_context.md")
rc, out = run(d, "--dry-run"); check("dry-run changes nothing", "dry-run" in out and md5(f"{d}/project_context.md") == b and os.path.exists(f"{d}/.save_recap_requested"))
print("ALL PASS" if all(res) else f"{res.count(False)} FAILED"); sys.exit(0 if all(res) else 1)
